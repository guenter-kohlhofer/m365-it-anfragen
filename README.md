# IT-Anfragen mit Power Automate und KI

**Fallstudie Microsoft 365: Eine IT-Anfrage per Formular wird von einer KI eingeordnet, bei Bedarf in Teams genehmigt und in SharePoint abgelegt. Feste Regeln sorgen dafür, dass die KI nichts freigibt, was ein Mensch freigeben muss.**

![Tests](https://github.com/guenter-kohlhofer/m365-it-anfragen/actions/workflows/tests.yml/badge.svg)

> **Ehrlicher Stand (27.11.2026):** Design, Regeln und Tests sind fertig. Der Flow ist **noch nicht in einem echten Microsoft-365-Tenant gelaufen**. Es gibt daher noch keine Screenshots. Was getestet ist und was nicht, steht unten in der Tabelle.

---

## Das Problem

In vielen kleinen und mittleren Betrieben kommen IT-Anfragen per Zuruf, Anruf oder E-Mail an einzelne Personen. Dann passiert immer dasselbe:
- Niemand sieht, was offen ist. Anfragen gehen im Postfach unter.
- Die IT fragt bei jeder zweiten Anfrage nach, worum es eigentlich geht.
- Neuanschaffungen und Admin-Rechte werden „schnell erledigt“, ohne dass die Abteilungsleitung zugestimmt hat.

Ein großes Ticketsystem ist für einen Betrieb mit 50 Leuten oft zu viel. Microsoft 365 ist aber meist schon da.

## Die Lösung

Nur Bordmittel aus Microsoft 365: **Forms, Power Automate, KI-Prompt, Teams-Genehmigungen, SharePoint, Outlook.**

```mermaid
flowchart LR
    A[Formular<br>Microsoft Forms] --> B[KI ordnet ein<br>Kategorie, Dringlichkeit,<br>Zusammenfassung]
    B --> C{Antwort gültig<br>und sicher?}
    C -- nein --> D[Schlagwort-Regeln<br>+ manuelle Prüfung]
    C -- ja --> E[Leitplanken<br>Genehmigung nie abschalten,<br>Dringlichkeit nie senken]
    D --> E
    E --> F[SharePoint-Liste<br>IT-Anfragen]
    F --> G[Bestätigungsmail]
    G --> H{Genehmigung<br>nötig?}
    H -- ja --> I[Genehmigung in Teams<br>durch Abteilungsleitung]
    H -- nein --> J[Post im passenden<br>IT-Kanal]
    I -- genehmigt --> J
    I -- abgelehnt --> K[Mail mit Begründung]
```

**Die KI schlägt vor, feste Regeln setzen die Grenzen:**

| Regel | Umsetzung |
|---|---|
| Kosten, Käufe und Admin-Rechte brauchen **immer** eine Freigabe | Die KI kann eine Genehmigung dazufordern, aber nie abschalten |
| Niemand wird kleingeredet | Die Dringlichkeit fällt nie unter die eigene Einschätzung; Ausfall bei mehreren Personen ist mindestens „Hoch“ |
| Unklare Fälle sieht ein Mensch | KI-Sicherheit unter 0,6 → „Manuelle Prüfung“ |
| Der Flow läuft auch ohne KI | Kaputtes JSON, Zeitüberschreitung oder keine Credits → Schlagwort-Regeln |
| Datensparsam | In Teams nur die Zusammenfassung; der Prompt weist an, keine sensiblen Daten zu übernehmen |
| Nachvollziehbar | Jede Zeile zeigt, ob die Einordnung von der KI, den Regeln oder einem Menschen stammt |

Details: [Formular](docs/01_formular.md) · [KI-Schritt und Prompt](docs/02_ki-schritt.md) · [Testplan](docs/03_testplan.md) · [Bauanleitung](docs/04_bauanleitung-testphase.md)

## Was ist getestet, was ist Entwurf?

| Teil | Datei | Stand |
|---|---|---|
| Regeln und Leitplanken | `simulation/it_anfragen/` | **getestet**, 24 Tests mit `pytest`, CI in GitHub Actions |
| Testfälle | `testdaten/anfragen.json` | **getestet** gegen die Regeln; KI-Antworten darin sind **von Hand geschrieben** |
| Flow-Definition | `flow/definition.json` | **Entwurf.** Aus den Regeln erzeugt, Struktur per Test geprüft, aber nicht importierbar: Verbindungen und IDs sind Platzhalter |
| KI-Antwort-Schema | `flow/ki-antwort.schema.json` | **getestet** (gleiches Schema in Python und Flow) |
| SharePoint-Listen | `sharepoint/listen-anlegen.ps1` | **Entwurf**, noch nicht gegen einen Tenant gelaufen |
| Formular, Teams, Genehmigung, Mail | `docs/` | **Entwurf** |
| Laufender Flow in Microsoft 365 | – | **offen**, geplant in einer 30-Tage-Testversion |

## Warum zuerst Python?

Die Logik eines Flows ist in Power Automate schwer zu testen: Man klickt sich durch, schickt ein Formular ab und schaut, was passiert. Deshalb steht jede Regel zuerst als kleiner, getesteter Python-Code da. Ein Skript erzeugt daraus die Ausdrücke für den Flow (`werkzeuge/flow_definition_erzeugen.py`), und ein Test schlägt fehl, wenn Flow und Regeln auseinanderlaufen.

```bash
pip install pytest
python -m pytest -q                       # 24 Tests
cd simulation && python -m it_anfragen ../testdaten/anfragen.json
```

Auszug aus [`demo/simulation-ausgabe.txt`](demo/simulation-ausgabe.txt):

```text
[T02] Zweiten Monitor bestellen
    Neuanschaffung | Niedrig | Status: Genehmigung ausstehend | Quelle: KI
    Genehmigung: leitung.planung@contoso-test.onmicrosoft.com
    Hinweis: Genehmigung durch Regel ergänzt
[T04] Drucker druckt nur leere Seiten
    Drucker | Normal | Status: Manuelle Prüfung | Quelle: Regeln
    Hinweis: KI-Antwort verworfen (Kein gültiges JSON: Expecting value), Regeln verwendet
```

Bei T02 hat die (simulierte) KI die Genehmigung vergessen. Die Regel fängt das ab.

## Erwarteter Nutzen (Schätzung, nicht gemessen)

- Jede Anfrage ist an einem Ort, mit Status, Kategorie und Verlauf.
- Die IT liest eine Zusammenfassung statt einer langen Mail.
- Freigaben sind dokumentiert, wer wann was genehmigt hat.

Zahlen zu Zeitersparnis und Trefferquote der KI werden erst nach dem Test im Tenant ergänzt.

## Hintergrund

Gebaut von Günter Kohlhofer ([Portfolio](https://guenter-kohlhofer.github.io/portfolio/)), IT-Techniker mit rund zehn Jahren Praxis in Support, Rollouts und Endgeräteverwaltung (Microsoft MD-100/MD-101). Spezifiziert und umgesetzt mit Claude als KI-Werkzeug.

## Lizenz
MIT
