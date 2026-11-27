# Bauanleitung für die Testphase

Ziel: In den 30 Tagen der Testversion alles einmal echt bauen, testen, belegen und die echte Flow-Definition exportieren. Geschätzter Aufwand: 4 bis 6 Abende zu je 2 Stunden (Schätzung).

## Vorher klären
- [ ] Eine Kreditkarte ist nötig. Die Testversion wird nach 30 Tagen automatisch zum bezahlten Jahresabo, wenn man nichts tut.
- [ ] Kalendereintrag für Tag 25: wiederkehrende Abrechnung prüfen.
- [ ] Eigene Gmail-Adresse nur als Kontakt angeben. Im Tenant entsteht ein neues Konto `name@TENANT.onmicrosoft.com`.

## Tag 1: Tenant
1. Microsoft 365 Business Standard Testversion starten (microsoft.com → Microsoft 365 → Für Unternehmen → Business Standard → Kostenlos testen). Firmenname z. B. „Kohlhofer Test“.
2. **Sofort** im Admin Center: Abrechnung → Ihre Produkte → Business Standard → wiederkehrende Abrechnung **aus**. Screenshot davon für dich ablegen.
3. Vier Testbenutzer anlegen (Leitung Planung, Leitung Lager, IT-Support, Mitarbeiter:in). Fiktive Namen.
4. Prüfen, ob unter make.powerautomate.com Power Automate geöffnet werden kann und ob „AI Builder“ bzw. „Prompts“ links im Menü auftauchen. Ergebnis notieren, das entscheidet Variante A oder B (siehe `02_ki-schritt.md`).

## Tag 2: Bausteine
5. Team „IT“ in Teams mit Kanälen laut `flow/definition.json` → `_teams_kanaele`.
6. SharePoint-Listen mit `sharepoint/listen-anlegen.ps1` oder von Hand nach dem Skript anlegen. Liste „Genehmiger“ befüllen.
7. Formular nach `01_formular.md`.

## Tag 3 und 4: Flow
8. Neuer automatisierter Cloud-Flow „IT-Anfragen“, Auslöser „Wenn eine neue Antwort übermittelt wird“.
9. Aktionen in der Reihenfolge aus `flow/definition.json` nachbauen. Die Codeansicht in Power Automate zeigt das gleiche Format, damit lässt sich jede Aktion vergleichen.
10. Bei „JSON analysieren“ das Schema aus `flow/ki-antwort.schema.json` einfügen. Bei `Fallback_Regeln` unter „Ausführen nach“ die Haken bei „ist fehlgeschlagen“, „wurde übersprungen“ und „hat Timeout“ setzen.

## Tag 5: Testen und belegen
11. Testplan `03_testplan.md` durchspielen, Ergebnisse in die Tabelle eintragen.
12. Screenshots: Ausführungsverlauf je Fall, SharePoint-Liste, Genehmigung in Teams, Bestätigungsmail. Testnamen sind fiktiv, keine echten Daten.
13. Flow exportieren: Lösungen → neue Lösung „IT-Anfragen“ → Flow hinzufügen → Exportieren (nicht verwaltet). Die ZIP und die echte `definition.json` ins Repo, Platzhalter-Entwurf ins Archiv.

## Danach
14. Im README den Status von „Entwurf“ auf „getestet am TT.MM.JJJJ“ ändern, nur für das, was wirklich lief.
15. Vor Ablauf: Tenant-Daten, die du behalten willst, exportieren. Danach nichts mehr tun, die Testversion läuft ohne Abrechnung aus.
