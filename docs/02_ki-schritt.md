# Der KI-Schritt

**Grundsatz: Die KI schlägt vor, feste Regeln setzen die Grenzen, und im Zweifel entscheidet ein Mensch.**

## Was die KI tut
Sie liest Betreff, Beschreibung und Abteilung und liefert genau ein JSON-Objekt:

```json
{
  "kategorie": "Netzwerk & WLAN",
  "dringlichkeit": "Hoch",
  "genehmigung_noetig": false,
  "grund": "",
  "zusammenfassung": "WLAN im Lager ausgefallen, Handscanner betroffen.",
  "personenbezogene_daten": false,
  "sicherheit": 0.9
}
```

Das Schema steht in [`flow/ki-antwort.schema.json`](../flow/ki-antwort.schema.json). Der Flow prüft die Antwort mit „JSON analysieren“. Passt sie nicht, läuft der Fallback mit Schlagwort-Regeln und die Anfrage geht an einen Menschen.

## Prompt (Entwurf, noch nicht im Tenant getestet)

```text
Du bist die Eingangsstelle einer IT-Abteilung in einem österreichischen Handwerksbetrieb.
Ordne die folgende IT-Anfrage ein. Antworte NUR mit einem JSON-Objekt, ohne Text davor oder danach.

Felder:
- kategorie: genau eines von "Hardware", "Software", "Zugang & Konto", "Netzwerk & WLAN",
  "Drucker", "Neuanschaffung", "Sonstiges". Neuanschaffung = etwas soll gekauft oder bestellt werden.
- dringlichkeit: "Niedrig", "Normal", "Hoch" oder "Kritisch".
  Kritisch nur, wenn mehrere Personen gar nicht arbeiten können oder ein Sicherheitsvorfall möglich ist.
- genehmigung_noetig: true bei Kosten, Neuanschaffungen, Admin-Rechten oder Zugriff auf sensible Daten.
- grund: kurzer Grund für die Genehmigung, sonst "".
- zusammenfassung: ein bis zwei sachliche Sätze auf Deutsch, höchstens 300 Zeichen.
  Keine Namen, keine Passwörter, keine Gesundheits- oder Sozialversicherungsdaten übernehmen.
- personenbezogene_daten: true, wenn die Anfrage sensible personenbezogene Daten enthält.
- sicherheit: Zahl von 0 bis 1, wie sicher du dir bei der Einordnung bist.

Anfrage:
{Anfrage}
```

## Die Leitplanken (fest im Flow, getestet in `simulation/`)

| Regel | Warum |
|---|---|
| Die KI darf eine Genehmigung nie abschalten, nur dazufordern. Kosten-, Kauf- und Admin-Wörter lösen sie immer aus. | Eine falsche KI-Antwort darf kein Geld ausgeben und keine Rechte vergeben. |
| Die Dringlichkeit fällt nie unter die Selbsteinschätzung. Ein Ausfall bei mehreren Personen ist mindestens „Hoch“. | Die KI soll niemanden kleinreden. |
| Sicherheit unter 0,6 → Status „Manuelle Prüfung“. | Unklare Fälle sieht ein Mensch. |
| Kaputtes JSON, Zeitüberschreitung oder keine KI-Credits → Schlagwort-Regeln + „Manuelle Prüfung“. | Der Flow läuft auch ohne KI weiter. |
| In Teams steht nur die Zusammenfassung, nie die volle Beschreibung. | Datenminimierung (DSGVO Art. 5). |

## Welche KI im Testtenant? (offen)

| Variante | Was nötig ist | Stand 27.11.2026 |
|---|---|---|
| A: AI Builder, Aktion „Prompt ausführen“ | AI-Builder-Testversion oder Credits im Tenant | **Unklar.** Die Microsoft-Seiten widersprechen sich, ob es eine AI-Builder-Testversion gibt. Laut Lizenz-FAQ (22.10.2026) fallen die 5.000 inkludierten AI-Builder-Credits mit 01.11.2026 weg, KI-Aktionen laufen über Copilot Credits. Im Tenant ausprobieren. |
| B: HTTP-Aufruf an ein Sprachmodell (Azure OpenAI oder Claude-API) | Power Automate Premium (HTTP ist ein Premium-Connector; Testversion laut FAQ 90 Tage) und einen API-Schlüssel | Kostet Cent-Beträge pro Anfrage. Schlüssel nie im Flow-Klartext, sondern als sichere Eingabe/Umgebungsvariable. |
| C: Nur Regeln | nichts | Funktioniert immer. Zeigt aber keinen KI-Schritt, daher nur Notlösung. |

Der Flow-Entwurf nutzt Variante A. Für B wird nur die Aktion `KI_Einordnung` getauscht, der Rest bleibt gleich.

## EU-KI-Verordnung
Die Einordnung von IT-Anfragen ist kein Hochrisiko-System im Sinn von Anhang III. Es gilt die KI-Kompetenzpflicht (Art. 4, seit 02.02.2025): Die IT-Mitarbeiter:innen, die mit den Vorschlägen arbeiten, sollen wissen, dass die Einordnung von einer KI stammt und falsch sein kann. Deshalb steht in jeder Zeile die Spalte „Quelle der Einordnung“. Das ist meine Einschätzung, keine Rechtsberatung.
