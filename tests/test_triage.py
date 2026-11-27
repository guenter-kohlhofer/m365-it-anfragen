import json

import pytest

from conftest import WURZEL
from it_anfragen.triage import Anfrage, verarbeite

FAELLE = {f["id"]: f for f in json.loads((WURZEL / "testdaten" / "anfragen.json").read_text(encoding="utf-8"))}


def lauf(fall_id):
    f = FAELLE[fall_id]
    return verarbeite(Anfrage(**f["anfrage"]), f["ki_antwort"])


def test_normalfall_uebernimmt_ki():
    e = lauf("T01")
    assert (e.kategorie, e.dringlichkeit, e.status, e.quelle) == ("Zugang & Konto", "Hoch", "Neu", "KI")
    assert not e.genehmigung_noetig and e.hinweise == []


def test_regel_ergaenzt_vergessene_genehmigung():
    e = lauf("T02")
    assert e.genehmigung_noetig
    assert e.status == "Genehmigung ausstehend"
    assert e.genehmiger == "leitung.planung@contoso-test.onmicrosoft.com"
    assert "Genehmigung durch Regel ergänzt" in e.hinweise


def test_ausfall_mehrerer_personen_mindestens_hoch():
    e = lauf("T03")
    assert e.dringlichkeit == "Hoch"
    assert any("angehoben" in h for h in e.hinweise)


def test_kaputtes_json_faellt_auf_regeln_zurueck():
    e = lauf("T04")
    assert e.quelle == "Regeln"
    assert e.kategorie == "Drucker"
    assert e.status == "Manuelle Prüfung"


def test_unsichere_ki_geht_an_menschen():
    e = lauf("T05")
    assert e.quelle == "KI"              # Codeblock ```json wird akzeptiert
    assert e.manuelle_pruefung and e.status == "Manuelle Prüfung"


def test_adminrechte_brauchen_genehmigung():
    e = lauf("T06")
    assert e.genehmigung_noetig and e.genehmiger.startswith("leitung.planung")


def test_personenbezogene_daten_werden_gemeldet():
    e = lauf("T07")
    assert any("Personenbezogene Daten" in h for h in e.hinweise)


def test_ohne_ki_nur_regeln():
    e = lauf("T08")
    assert (e.quelle, e.kategorie, e.status) == ("Regeln", "Software", "Neu")
    assert e.zusammenfassung == "Outlook stürzt beim Öffnen von Anhängen ab."


def test_ki_kann_dringlichkeit_nicht_unter_selbsteinschaetzung_senken():
    a = Anfrage("X", "x@y", "Lager", "Monitor flackert", "Bildschirm flackert", dringlichkeit="Hoch")
    ki = json.dumps({"kategorie": "Hardware", "dringlichkeit": "Niedrig", "genehmigung_noetig": False,
                     "zusammenfassung": "Monitor flackert.", "personenbezogene_daten": False, "sicherheit": 0.9})
    assert verarbeite(a, ki).dringlichkeit == "Hoch"


def test_unbekannte_abteilung_geht_an_it_leitung():
    a = Anfrage("X", "x@y", "Gibt es nicht", "Laptop kaufen", "Neuer Laptop nötig")
    e = verarbeite(a, None)
    assert e.genehmiger == "it-leitung@contoso-test.onmicrosoft.com"


@pytest.mark.parametrize("ki", [
    '{"kategorie": "Telefonie", "dringlichkeit": "Normal", "genehmigung_noetig": false, "zusammenfassung": "x", "personenbezogene_daten": false, "sicherheit": 0.9}',
    '{"kategorie": "Hardware", "dringlichkeit": "Sofort", "genehmigung_noetig": false, "zusammenfassung": "x", "personenbezogene_daten": false, "sicherheit": 0.9}',
    '{"kategorie": "Hardware", "dringlichkeit": "Normal", "genehmigung_noetig": "nein", "zusammenfassung": "x", "personenbezogene_daten": false, "sicherheit": 0.9}',
    '{"kategorie": "Hardware", "dringlichkeit": "Normal", "genehmigung_noetig": false, "zusammenfassung": "x", "personenbezogene_daten": false, "sicherheit": 1.7}',
    '{"kategorie": "Hardware", "dringlichkeit": "Normal", "genehmigung_noetig": false, "zusammenfassung": "x", "personenbezogene_daten": false, "sicherheit": true}',
    '{"kategorie": "Hardware", "dringlichkeit": "Normal", "genehmigung_noetig": false, "zusammenfassung": "  ", "personenbezogene_daten": false, "sicherheit": 0.9}',
    '{"kategorie": "Hardware"}',
    '[1, 2, 3]',
])
def test_ungueltige_ki_antworten_werden_verworfen(ki):
    e = verarbeite(Anfrage("X", "x@y", "Lager", "Maus defekt", "Maus geht nicht"), ki)
    assert e.quelle == "Regeln" and e.status == "Manuelle Prüfung"
