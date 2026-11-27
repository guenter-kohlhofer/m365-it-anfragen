# Formular „IT-Anfrage“ (Microsoft Forms)

**Status: Entwurf.** Im Testtenant anlegen mit „Nur Personen in meiner Organisation können antworten“ und „Name aufzeichnen“. So kommt die E-Mail-Adresse ohne Eingabe mit und niemand kann anonym Anfragen schicken.

| Nr. | Frage | Typ | Pflicht | Hinweis |
|---|---|---|---|---|
| 1 | Worum geht es? (kurz) | Text, kurz | ja | wird zum Titel in SharePoint |
| 2 | Was ist passiert oder was brauchen Sie? | Text, lang | ja | Hinweis im Formular: „Bitte keine Passwörter, Gesundheitsdaten oder SV-Nummern eintragen.“ |
| 3 | Abteilung | Auswahl: Verwaltung, Montage, Planung, Lager | ja | steuert, wer genehmigt |
| 4 | Wie dringend ist es für Sie? | Auswahl: Niedrig, Normal, Hoch | ja | „Kritisch“ vergibt nur die IT oder die KI |
| 5 | Betrifft es mehrere Personen? | Ja/Nein | ja | hebt Ausfälle auf mindestens „Hoch“ |

Im Flow heißen die Felder nicht „Frage 1“, sondern bekommen IDs wie `r3f9…`. In `flow/definition.json` stehen dafür Platzhalter wie `FRAGE_ID_BETREFF`.
