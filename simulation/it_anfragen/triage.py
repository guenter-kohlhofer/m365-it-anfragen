"""Verarbeitet eine Anfrage so, wie der Flow es tut: KI-Vorschlag + Leitplanken.

Grundsatz: Die KI schlägt vor, die Regeln entscheiden die Grenzen.
- Die KI darf eine Genehmigung nie abschalten, nur zusätzlich verlangen.
- Die KI darf die Dringlichkeit nie unter die Wahl der Person oder die Regel-Untergrenze senken.
- Ist die KI unsicher oder ihre Antwort kaputt, prüft ein Mensch.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

from . import regeln
from .konfiguration import GENEHMIGER, GENEHMIGER_STANDARD, KANAL, MAX_ZUSAMMENFASSUNG, MIN_SICHERHEIT
from .schema import UngueltigeKiAntwort, pruefe_ki_antwort


@dataclass
class Anfrage:
    name: str
    email: str
    abteilung: str
    betreff: str
    beschreibung: str
    dringlichkeit: str = "Normal"      # Selbsteinschätzung im Formular
    mehrere_betroffen: bool = False

    @property
    def text(self) -> str:
        return f"{self.betreff}\n{self.beschreibung}"


@dataclass
class Ergebnis:
    """Entspricht einer Zeile in der SharePoint-Liste „IT-Anfragen“."""
    titel: str
    kategorie: str
    dringlichkeit: str
    zusammenfassung: str
    genehmigung_noetig: bool
    genehmiger: str
    teams_kanal: str
    status: str
    quelle: str                  # "KI" oder "Regeln"
    manuelle_pruefung: bool
    hinweise: list[str]

    def als_dict(self) -> dict:
        return asdict(self)


def verarbeite(anfrage: Anfrage, ki_text: str | None) -> Ergebnis:
    hinweise: list[str] = []
    manuell = False

    ki = None
    if ki_text is None:
        hinweise.append("KI-Schritt nicht ausgeführt, Regeln verwendet")
    else:
        try:
            ki = pruefe_ki_antwort(ki_text)
        except UngueltigeKiAntwort as fehler:
            hinweise.append(f"KI-Antwort verworfen ({fehler}), Regeln verwendet")
            manuell = True

    if ki is not None:
        quelle = "KI"
        kategorie = ki.kategorie
        dringlichkeit = ki.dringlichkeit
        zusammenfassung = ki.zusammenfassung[:MAX_ZUSAMMENFASSUNG]
        genehmigung = ki.genehmigung_noetig
        if ki.sicherheit < MIN_SICHERHEIT:
            manuell = True
            hinweise.append(f"KI unsicher ({ki.sicherheit:.2f} < {MIN_SICHERHEIT})")
        if ki.personenbezogene_daten:
            hinweise.append("Personenbezogene Daten erkannt: Beschreibung nicht in Teams posten")
    else:
        quelle = "Regeln"
        kategorie = regeln.kategorie_nach_regeln(anfrage.text)
        dringlichkeit = "Normal"
        zusammenfassung = regeln.kurzfassung(anfrage.beschreibung or anfrage.betreff, MAX_ZUSAMMENFASSUNG)
        genehmigung = False

    # Leitplanke 1: Genehmigung kann nur dazukommen.
    if regeln.braucht_genehmigung(anfrage.text, kategorie) and not genehmigung:
        genehmigung = True
        hinweise.append("Genehmigung durch Regel ergänzt")

    # Leitplanke 2: Dringlichkeit nie unter Selbsteinschätzung oder Regel-Untergrenze.
    untergrenze = regeln.hoeher(
        anfrage.dringlichkeit,
        regeln.mindest_dringlichkeit(anfrage.text, kategorie, anfrage.mehrere_betroffen),
    )
    if regeln.hoeher(dringlichkeit, untergrenze) != dringlichkeit:
        hinweise.append(f"Dringlichkeit von {dringlichkeit} auf {untergrenze} angehoben")
        dringlichkeit = untergrenze

    if manuell:
        status = "Manuelle Prüfung"
    elif genehmigung:
        status = "Genehmigung ausstehend"
    else:
        status = "Neu"

    return Ergebnis(
        titel=anfrage.betreff.strip()[:255] or "(ohne Betreff)",
        kategorie=kategorie,
        dringlichkeit=dringlichkeit,
        zusammenfassung=zusammenfassung,
        genehmigung_noetig=genehmigung,
        genehmiger=GENEHMIGER.get(anfrage.abteilung, GENEHMIGER_STANDARD) if genehmigung else "",
        teams_kanal=KANAL[kategorie],
        status=status,
        quelle=quelle,
        manuelle_pruefung=manuell,
        hinweise=hinweise,
    )
