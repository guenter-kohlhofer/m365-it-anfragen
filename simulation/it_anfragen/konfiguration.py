"""Feste Werte, die im Flow als Variablen bzw. in einer SharePoint-Liste liegen."""

KATEGORIEN = [
    "Hardware",
    "Software",
    "Zugang & Konto",
    "Netzwerk & WLAN",
    "Drucker",
    "Neuanschaffung",
    "Sonstiges",
]

DRINGLICHKEITEN = ["Niedrig", "Normal", "Hoch", "Kritisch"]

# Ab welcher KI-Sicherheit das Ergebnis ohne Blick eines Menschen übernommen wird.
MIN_SICHERHEIT = 0.6

# Maximale Länge der Zusammenfassung (SharePoint-Spalte „Mehrere Textzeilen“, Teams-Karte).
MAX_ZUSAMMENFASSUNG = 300

# Abteilung -> Genehmiger:in (im Tenant: SharePoint-Liste „Genehmiger“). Fiktive Adressen.
GENEHMIGER = {
    "Verwaltung": "leitung.verwaltung@contoso-test.onmicrosoft.com",
    "Montage": "leitung.montage@contoso-test.onmicrosoft.com",
    "Planung": "leitung.planung@contoso-test.onmicrosoft.com",
    "Lager": "leitung.lager@contoso-test.onmicrosoft.com",
}
GENEHMIGER_STANDARD = "it-leitung@contoso-test.onmicrosoft.com"

# Kategorie -> Teams-Kanal des IT-Teams.
KANAL = {
    "Hardware": "IT-Support / Arbeitsplatz",
    "Software": "IT-Support / Arbeitsplatz",
    "Zugang & Konto": "IT-Support / Konten",
    "Netzwerk & WLAN": "IT-Support / Infrastruktur",
    "Drucker": "IT-Support / Arbeitsplatz",
    "Neuanschaffung": "IT-Support / Beschaffung",
    "Sonstiges": "IT-Support / Allgemein",
}
