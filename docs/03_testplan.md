# Testplan

## Schon getestet (ohne Microsoft 365)
Die Regeln des Flows sind in `simulation/it_anfragen/` als Python-Code nachgebaut und mit `pytest` geprüft (24 Tests, laufen in GitHub Actions). Die KI-Antworten in `testdaten/anfragen.json` sind **von Hand geschrieben**, nicht von einer echten KI erzeugt. Sie stellen gezielt Fehlerfälle nach: vergessene Genehmigung, zu niedrige Dringlichkeit, kaputtes JSON, unsichere KI.

Außerdem prüfen Tests, dass `flow/definition.json` dieselben Kategorien, dasselbe Schema und dieselbe Schwelle nutzt wie der Python-Code, und dass jeder `runAfter`-Verweis auf eine existierende Aktion zeigt.

## Im Testtenant zu testen
Jeder Fall wird einmal über das echte Formular eingereicht. Belegt wird mit Screenshot des Flow-Laufs (Ausführungsverlauf) und der SharePoint-Zeile.

| Fall | Eingabe | Erwartung | Ergebnis |
|---|---|---|---|
| T01 | Passwort abgelaufen | Zugang & Konto, Hoch, Status Neu, Mail an Antragsteller:in, Post in Teams | offen |
| T02 | Zweiten Monitor bestellen | Neuanschaffung, Genehmigung an Leitung Planung, nach Freigabe Status Genehmigt | offen |
| T02b | wie T02, Leitung lehnt ab | Status Abgelehnt, Ablehnungsmail mit Kommentar | offen |
| T03 | WLAN im ganzen Lager weg, mehrere Personen | mindestens Hoch | offen |
| T04 | KI absichtlich gestört (Prompt verlangt Fließtext) | Fallback-Zweig läuft, Status Manuelle Prüfung, Quelle Regeln | offen |
| T05 | Sehr vage Beschreibung | Sicherheit niedrig → Manuelle Prüfung | offen |
| T06 | Lokale Admin-Rechte | Genehmigung, auch wenn die KI „false“ sagt | offen |
| T07 | Text mit SV-Nummer | Zusammenfassung ohne SV-Nummer, in Teams keine Beschreibung | offen |
| T08 | KI-Aktion deaktiviert | Flow läuft trotzdem durch | offen |

## Kennzahlen, die im Test erhoben werden
- Laufzeit vom Absenden bis zur Bestätigungsmail (aus dem Ausführungsverlauf).
- Anteil der Fälle, die die KI richtig eingeordnet hat (bei 20 bis 30 Testanfragen, Ergebnis ehrlich angeben, auch wenn es schlecht ist).
- Wie oft eine Leitplanke eingegriffen hat.

**Nicht behaupten**, was nicht gemessen wurde. Eine geschätzte Zeitersparnis bleibt als Schätzung gekennzeichnet.
