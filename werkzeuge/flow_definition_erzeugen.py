"""Erzeugt flow/definition.json aus den Python-Regeln.

So können Schlagwörter, Schwellen und Kategorien im Flow nicht von den
getesteten Regeln abweichen. Aufruf: python werkzeuge/flow_definition_erzeugen.py

WICHTIG: Das Ergebnis ist ein ENTWURF im Format der Power-Automate-Codeansicht
(Workflow Definition Language). Verbindungen, Formular-Feld-IDs, Listen-IDs und
die Prompt-ID sind Platzhalter. Erst nach dem Bau im Tenant wird die echte
Definition exportiert und hier ersetzt.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WURZEL / "simulation"))

from it_anfragen import regeln  # noqa: E402
from it_anfragen.konfiguration import KANAL, MAX_ZUSAMMENFASSUNG, MIN_SICHERHEIT  # noqa: E402

T = "outputs('Text_klein')"


def enthaelt_eines(woerter: list[str]) -> str:
    teile = [f"contains({T}, '{w}')" for w in woerter]
    return teile[0] if len(teile) == 1 else f"or({', '.join(teile)})"


def kategorie_ausdruck() -> str:
    ausdruck = "'Sonstiges'"
    for kategorie, woerter in reversed(regeln.SCHLAGWOERTER):
        ausdruck = f"if({enthaelt_eines(woerter)}, '{kategorie}', {ausdruck})"
    return "@" + ausdruck


def op(api: str, operation: str, parameter: dict, run_after: dict | None = None, **extra) -> dict:
    a = {
        "type": "OpenApiConnection",
        "inputs": {
            "host": {"connectionName": api, "operationId": operation, "apiId": f"/providers/Microsoft.PowerApps/apis/{api}"},
            "parameters": parameter,
            "authentication": "@parameters('$authentication')",
        },
        "runAfter": run_after or {},
    }
    a.update(extra)
    return a


def setze(var: str, wert, run_after: dict | None = None) -> dict:
    return {"type": "SetVariable", "inputs": {"name": var, "value": wert}, "runAfter": run_after or {}}


F = "outputs('Antwortdetails_abrufen')?['body/{}']"   # Platzhalter-Feld-IDs aus Microsoft Forms
FELD = {k: "@{" + F.format(v) + "}" for k, v in {
    "betreff": "FRAGE_ID_BETREFF", "beschreibung": "FRAGE_ID_BESCHREIBUNG",
    "abteilung": "FRAGE_ID_ABTEILUNG", "dringlichkeit": "FRAGE_ID_DRINGLICHKEIT",
    "mehrere": "FRAGE_ID_MEHRERE_BETROFFEN", "email": "responder", "name": "FRAGE_ID_NAME"}.items()}

SP = {"dataset": "https://TENANT.sharepoint.com/sites/IT", "table": "LISTEN_ID_IT_ANFRAGEN"}


def init(name: str, typ: str, wert, nach: str) -> tuple[str, dict]:
    return name, {"type": "InitializeVariable",
                  "inputs": {"variables": [{"name": name.removeprefix("Init_"), "type": typ, "value": wert}]},
                  "runAfter": {nach: ["Succeeded"]}}


def baue() -> dict:
    a: dict = {}
    a["Antwortdetails_abrufen"] = op("shared_microsoftforms", "GetFormResponseById",
                                     {"form_id": "FORMULAR_ID", "response_id": "@triggerOutputs()?['body/resourceData/responseId']"})
    a["Text_klein"] = {"type": "Compose", "inputs": f"@toLower(concat({F.format('FRAGE_ID_BETREFF')}, ' ', {F.format('FRAGE_ID_BESCHREIBUNG')}))",
                       "runAfter": {"Antwortdetails_abrufen": ["Succeeded"]}}
    vorher = "Text_klein"
    for name, typ, wert in [("Init_varKategorie", "string", ""), ("Init_varDringlichkeit", "string", "Normal"),
                            ("Init_varGenehmigung", "boolean", False), ("Init_varZusammenfassung", "string", ""),
                            ("Init_varQuelle", "string", "KI"), ("Init_varManuell", "boolean", False),
                            ("Init_varHinweise", "array", [])]:
        k, v = init(name, typ, wert, vorher)
        a[k] = v
        vorher = k

    prompt_eingabe = f"Betreff: {FELD['betreff']}\nBeschreibung: {FELD['beschreibung']}\nAbteilung: {FELD['abteilung']}"
    a["KI_Einordnung"] = op(
        "shared_commondataserviceforapps", "aibuilderpredict_customprompt",
        {"recordId": "PROMPT_ID_IT_ANFRAGEN", "item/requestv2/Anfrage": prompt_eingabe},
        {vorher: ["Succeeded"]},
        description="AI Builder: Prompt ausführen. operationId und Feldnamen nach bestem Wissen, beim Bau aus dem echten Export übernehmen.")
    a["KI-Antwort_pruefen"] = {
        "type": "ParseJson",
        "inputs": {"content": "@outputs('KI_Einordnung')?['body/responsev2/predictionOutput/text']",
                   "schema": json.loads((WURZEL / "flow" / "ki-antwort.schema.json").read_text(encoding="utf-8"))},
        "runAfter": {"KI_Einordnung": ["Succeeded"]}}

    k = "body('KI-Antwort_pruefen')"
    a["KI_uebernehmen"] = {"type": "Scope", "runAfter": {"KI-Antwort_pruefen": ["Succeeded"]}, "actions": {
        "Kategorie_KI": setze("varKategorie", f"@{k}?['kategorie']"),
        "Dringlichkeit_KI": setze("varDringlichkeit", f"@{k}?['dringlichkeit']", {"Kategorie_KI": ["Succeeded"]}),
        "Genehmigung_KI": setze("varGenehmigung", f"@{k}?['genehmigung_noetig']", {"Dringlichkeit_KI": ["Succeeded"]}),
        "Zusammenfassung_KI": setze("varZusammenfassung", f"@{k}?['zusammenfassung']", {"Genehmigung_KI": ["Succeeded"]}),
        "KI_unsicher": {"type": "If", "runAfter": {"Zusammenfassung_KI": ["Succeeded"]},
                        "expression": {"less": [f"@float({k}?['sicherheit'])", MIN_SICHERHEIT]},
                        "actions": {"Manuell_wegen_Unsicherheit": setze("varManuell", True)},
                        "else": {"actions": {}}},
    }}
    a["Fallback_Regeln"] = {"type": "Scope", "runAfter": {"KI-Antwort_pruefen": ["Failed", "Skipped", "TimedOut"]},
                            "description": "Läuft, wenn die KI ausfällt (z. B. keine Credits) oder ungültiges JSON liefert.",
                            "actions": {
        "Kategorie_Regeln": setze("varKategorie", kategorie_ausdruck()),
        "Zusammenfassung_Regeln": setze("varZusammenfassung",
                                        f"@{{take({F.format('FRAGE_ID_BESCHREIBUNG')}, {MAX_ZUSAMMENFASSUNG})}}",
                                        {"Kategorie_Regeln": ["Succeeded"]}),
        "Quelle_Regeln": setze("varQuelle", "Regeln", {"Zusammenfassung_Regeln": ["Succeeded"]}),
        "Manuell_wegen_Fallback": setze("varManuell", True, {"Quelle_Regeln": ["Succeeded"]}),
    }}

    genehmigung_bedingung = {"or": [
        {"equals": ["@variables('varKategorie')", "Neuanschaffung"]},
        *[{"contains": [f"@{T}", w]} for w in regeln.GENEHMIGUNG_WOERTER]]}
    a["Leitplanken"] = {"type": "Scope",
                        "runAfter": {"KI_uebernehmen": ["Succeeded", "Skipped"], "Fallback_Regeln": ["Succeeded", "Skipped"]},
                        "description": "Die KI schlägt vor, diese Regeln setzen die Grenzen.",
                        "actions": {
        "Dringlichkeit_mind_Selbsteinschaetzung": {
            "type": "Compose", "runAfter": {},
            "description": "Höhere von KI-Dringlichkeit und Selbsteinschätzung. Reihenfolge über die Position im Text.",
            "inputs": "@if(greater(indexOf('Niedrig Normal Hoch Kritisch', " + F.format("FRAGE_ID_DRINGLICHKEIT")
                      + "), indexOf('Niedrig Normal Hoch Kritisch', variables('varDringlichkeit'))), "
                      + F.format("FRAGE_ID_DRINGLICHKEIT") + ", variables('varDringlichkeit'))"},
        "Selbsteinschaetzung_uebernehmen": setze("varDringlichkeit", "@outputs('Dringlichkeit_mind_Selbsteinschaetzung')",
                                                 {"Dringlichkeit_mind_Selbsteinschaetzung": ["Succeeded"]}),
        "Genehmigung_ergaenzen": {"type": "If", "expression": genehmigung_bedingung,
                                  "actions": {"Genehmigung_erzwingen": setze("varGenehmigung", True)},
                                  "else": {"actions": {}}, "runAfter": {"Selbsteinschaetzung_uebernehmen": ["Succeeded"]}},
        "Dringlichkeit_Untergrenze": {"type": "If", "runAfter": {"Genehmigung_ergaenzen": ["Succeeded"]},
                                      "description": "Nie unter die Selbsteinschätzung. Ausfall bei mehreren Personen: mindestens Hoch. (Vereinfachte Darstellung der Python-Regel.)",
                                      "expression": {"and": [
                                          {"equals": [FELD["mehrere"], "Ja"]},
                                          {"or": [{"equals": ["@variables('varKategorie')", "Netzwerk & WLAN"]},
                                                  {"equals": ["@variables('varKategorie')", "Zugang & Konto"]},
                                                  *[{"contains": [f"@{T}", w]} for w in regeln.AUSFALL_WOERTER]]},
                                          {"or": [{"equals": ["@variables('varDringlichkeit')", "Niedrig"]},
                                                  {"equals": ["@variables('varDringlichkeit')", "Normal"]}]}]},
                                      "actions": {"Auf_Hoch_setzen": setze("varDringlichkeit", "Hoch")},
                                      "else": {"actions": {}}},
    }}

    a["Eintrag_anlegen"] = op("shared_sharepointonline", "PostItem", {
        **SP,
        "item/Title": FELD["betreff"],
        "item/Kategorie/Value": "@variables('varKategorie')",
        "item/Dringlichkeit/Value": "@variables('varDringlichkeit')",
        "item/Zusammenfassung": "@variables('varZusammenfassung')",
        "item/Beschreibung": FELD["beschreibung"],
        "item/Antragsteller/Claims": FELD["email"],
        "item/Abteilung/Value": FELD["abteilung"],
        "item/GenehmigungNoetig": "@variables('varGenehmigung')",
        "item/Quelle/Value": "@variables('varQuelle')",
        "item/Status/Value": "@if(variables('varManuell'), 'Manuelle Prüfung', if(variables('varGenehmigung'), 'Genehmigung ausstehend', 'Neu'))",
    }, {"Leitplanken": ["Succeeded"]})

    a["Bestaetigung_senden"] = op("shared_office365", "SendEmailV2", {
        "emailMessage/To": FELD["email"],
        "emailMessage/Subject": "IT-Anfrage erhalten: @{body('Eintrag_anlegen')?['Title']} (Nr. @{body('Eintrag_anlegen')?['ID']})",
        "emailMessage/Body": "<p>Danke, Ihre Anfrage ist bei der IT eingelangt.</p><p>Einordnung: @{variables('varKategorie')}, Dringlichkeit @{variables('varDringlichkeit')}.</p><p>@{if(variables('varGenehmigung'), 'Diese Anfrage braucht eine Freigabe Ihrer Abteilungsleitung. Wir melden uns, sobald sie vorliegt.', 'Wir kümmern uns darum.')}</p>",
    }, {"Eintrag_anlegen": ["Succeeded"]})

    teams = lambda name, nach: (name, op("shared_teams", "PostMessageToConversation", {  # noqa: E731
        "poster": "Flow bot", "location": "Channel",
        "body/recipient/groupId": "TEAM_ID_IT", "body/recipient/channelId": "KANAL_ID_NACH_KATEGORIE",
        "body/messageBody": "<p><b>Neue IT-Anfrage Nr. @{body('Eintrag_anlegen')?['ID']}</b> (@{variables('varKategorie')}, @{variables('varDringlichkeit')})</p><p>@{variables('varZusammenfassung')}</p><p>Quelle der Einordnung: @{variables('varQuelle')}</p>",
    }, nach, description="Postet nur die Zusammenfassung, nie die volle Beschreibung (Datenschutz)."))

    update = lambda status, nach: op("shared_sharepointonline", "PatchItem",  # noqa: E731
                                     {**SP, "id": "@body('Eintrag_anlegen')?['ID']", "item/Status/Value": status}, nach)

    n1, t1 = teams("Teams_nach_Freigabe", {"Status_Genehmigt": ["Succeeded"]})
    n2, t2 = teams("Teams_ohne_Freigabe", {})
    a["Genehmigung_noetig"] = {"type": "If", "runAfter": {"Bestaetigung_senden": ["Succeeded"]},
                               "expression": {"and": [{"equals": ["@variables('varGenehmigung')", True]},
                                                      {"equals": ["@variables('varManuell')", False]}]},
                               "actions": {
        "Genehmigung_einholen": op("shared_approvals", "StartAndWaitForAnApproval", {
            "approvalType": "Basic",
            "WebhookApprovalCreationInput/title": "IT-Anfrage freigeben: @{body('Eintrag_anlegen')?['Title']}",
            "WebhookApprovalCreationInput/assignedTo": "@{body('Genehmiger_suchen')?['value']?[0]?['Genehmiger']?['Email']}",
            "WebhookApprovalCreationInput/details": "@{variables('varZusammenfassung')}\n\nAntragsteller: " + FELD["name"] + "\nKategorie: @{variables('varKategorie')}",
            "WebhookApprovalCreationInput/itemLink": "@body('Eintrag_anlegen')?['{Link}']",
            "WebhookApprovalCreationInput/itemLinkDescription": "Anfrage in SharePoint öffnen",
            "WebhookApprovalCreationInput/enableNotifications": True,
        }, {"Genehmiger_suchen": ["Succeeded"]}),
        "Genehmiger_suchen": op("shared_sharepointonline", "GetItems", {
            "dataset": SP["dataset"], "table": "LISTEN_ID_GENEHMIGER",
            "$filter": "Abteilung eq '" + FELD["abteilung"] + "'", "$top": 1}),
        "Ergebnis_der_Freigabe": {"type": "If", "runAfter": {"Genehmigung_einholen": ["Succeeded"]},
                                  "expression": {"equals": ["@body('Genehmigung_einholen')?['outcome']", "Approve"]},
                                  "actions": {"Status_Genehmigt": update("Genehmigt", {}), n1: t1},
                                  "else": {"actions": {
                                      "Status_Abgelehnt": update("Abgelehnt", {}),
                                      "Ablehnung_mitteilen": op("shared_office365", "SendEmailV2", {
                                          "emailMessage/To": FELD["email"],
                                          "emailMessage/Subject": "IT-Anfrage abgelehnt: @{body('Eintrag_anlegen')?['Title']}",
                                          "emailMessage/Body": "<p>Ihre Abteilungsleitung hat die Anfrage nicht freigegeben.</p><p>Kommentar: @{body('Genehmigung_einholen')?['responses']?[0]?['comments']}</p>",
                                      }, {"Status_Abgelehnt": ["Succeeded"]})}}},
    }, "else": {"actions": {n2: t2}}}

    return {
        "_hinweis": "ENTWURF, nicht importierbar. Erzeugt von werkzeuge/flow_definition_erzeugen.py. Platzhalter in GROSSBUCHSTABEN. Nach dem Bau im Testtenant durch den echten Export ersetzen.",
        "_teams_kanaele": KANAL,
        "connectionReferences": {api: {"connectionName": "VERBINDUNG", "source": "Invoker", "id": f"/providers/Microsoft.PowerApps/apis/{api}"}
                                 for api in ["shared_microsoftforms", "shared_commondataserviceforapps", "shared_sharepointonline",
                                             "shared_office365", "shared_teams", "shared_approvals"]},
        "definition": {
            "$schema": "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
            "contentVersion": "1.0.0.0",
            "parameters": {"$connections": {"defaultValue": {}, "type": "Object"},
                           "$authentication": {"defaultValue": {}, "type": "SecureObject"}},
            "triggers": {"Neue_Formularantwort": {
                "type": "OpenApiConnectionWebhook",
                "inputs": {"host": {"connectionName": "shared_microsoftforms", "operationId": "CreateFormWebhook",
                                    "apiId": "/providers/Microsoft.PowerApps/apis/shared_microsoftforms"},
                           "parameters": {"form_id": "FORMULAR_ID"},
                           "authentication": "@parameters('$authentication')"}}},
            "actions": a,
        },
    }


if __name__ == "__main__":
    ziel = WURZEL / "flow" / "definition.json"
    ziel.write_text(json.dumps(baue(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"geschrieben: {ziel.relative_to(WURZEL)}")
