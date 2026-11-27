"""Prüft die Antwort des KI-Schritts.

Im Flow übernimmt das die Aktion „JSON analysieren“ mit demselben Schema
(siehe flow/ki-antwort.schema.json). Schlägt sie fehl, läuft der Fallback-Zweig.
"""
from __future__ import annotations

import json
from dataclasses import dataclass

from .konfiguration import DRINGLICHKEITEN, KATEGORIEN

PFLICHTFELDER = {
    "kategorie": str,
    "dringlichkeit": str,
    "genehmigung_noetig": bool,
    "zusammenfassung": str,
    "personenbezogene_daten": bool,
    "sicherheit": (int, float),
}


@dataclass
class KiAntwort:
    kategorie: str
    dringlichkeit: str
    genehmigung_noetig: bool
    zusammenfassung: str
    personenbezogene_daten: bool
    sicherheit: float
    grund: str = ""


class UngueltigeKiAntwort(ValueError):
    """Die KI hat kein brauchbares JSON geliefert."""


def _json_aus_text(text: str) -> dict:
    """Sprachmodelle verpacken JSON gern in ```json ... ```. Das wird entfernt."""
    t = text.strip()
    if t.startswith("```"):
        t = t.split("\n", 1)[1] if "\n" in t else ""
        if t.rstrip().endswith("```"):
            t = t.rstrip()[:-3]
    try:
        daten = json.loads(t)
    except json.JSONDecodeError as fehler:
        raise UngueltigeKiAntwort(f"Kein gültiges JSON: {fehler.msg}") from None
    if not isinstance(daten, dict):
        raise UngueltigeKiAntwort("JSON ist kein Objekt")
    return daten


def pruefe_ki_antwort(text: str) -> KiAntwort:
    daten = _json_aus_text(text)
    for feld, typ in PFLICHTFELDER.items():
        if feld not in daten:
            raise UngueltigeKiAntwort(f"Feld fehlt: {feld}")
        wert = daten[feld]
        # bool ist in Python auch int: bei der Sicherheit ausdrücklich ablehnen
        if feld == "sicherheit" and isinstance(wert, bool):
            raise UngueltigeKiAntwort("sicherheit muss eine Zahl sein")
        if not isinstance(wert, typ):
            raise UngueltigeKiAntwort(f"Falscher Typ bei {feld}")
    if daten["kategorie"] not in KATEGORIEN:
        raise UngueltigeKiAntwort(f"Unbekannte Kategorie: {daten['kategorie']}")
    if daten["dringlichkeit"] not in DRINGLICHKEITEN:
        raise UngueltigeKiAntwort(f"Unbekannte Dringlichkeit: {daten['dringlichkeit']}")
    if not 0 <= daten["sicherheit"] <= 1:
        raise UngueltigeKiAntwort("sicherheit muss zwischen 0 und 1 liegen")
    if not daten["zusammenfassung"].strip():
        raise UngueltigeKiAntwort("Zusammenfassung ist leer")
    return KiAntwort(
        kategorie=daten["kategorie"],
        dringlichkeit=daten["dringlichkeit"],
        genehmigung_noetig=daten["genehmigung_noetig"],
        zusammenfassung=daten["zusammenfassung"].strip(),
        personenbezogene_daten=daten["personenbezogene_daten"],
        sicherheit=float(daten["sicherheit"]),
        grund=str(daten.get("grund", "")),
    )
