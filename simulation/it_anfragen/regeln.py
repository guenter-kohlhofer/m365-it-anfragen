"""Feste Regeln: Fallback ohne KI und Leitplanken über der KI.

Im Flow: Bedingungen mit contains(toLower(...), '...').
"""
from __future__ import annotations

from .konfiguration import DRINGLICHKEITEN

# Reihenfolge zählt: die erste passende Kategorie gewinnt.
SCHLAGWOERTER = [
    ("Neuanschaffung", ["neuer laptop", "neues notebook", "neuen monitor", "zweiten monitor",
                        "anschaffen", "bestellen", "kaufen", "neue lizenz", "lizenz kaufen"]),
    ("Zugang & Konto", ["passwort", "kennwort", "gesperrt", "anmeld", "login", "mfa",
                        "authenticator", "zugriff", "berechtigung", "freigabe", "konto"]),
    ("Netzwerk & WLAN", ["wlan", "wifi", "netzwerk", "internet", "vpn", "lan", "keine verbindung"]),
    ("Drucker", ["drucker", "druck", "scanner", "toner"]),
    ("Hardware", ["laptop", "notebook", "monitor", "bildschirm", "maus", "tastatur",
                  "dockingstation", "akku", "headset", "handy", "smartphone"]),
    ("Software", ["outlook", "teams", "excel", "word", "onedrive", "sharepoint", "programm",
                  "software", "update", "app ", "absturz", "fehlermeldung"]),
]

# Wörter, die immer eine Genehmigung auslösen (Kosten oder erweiterte Rechte).
GENEHMIGUNG_WOERTER = ["admin", "administrator", "lokale rechte", "installationsrechte",
                       "kosten", "bestellen", "kaufen", "anschaffen", "lizenz"]

AUSFALL_WOERTER = ["niemand", "alle", "ganze abteilung", "gesamte", "ausgefallen", "geht nichts"]


def kategorie_nach_regeln(text: str) -> str:
    t = text.lower()
    for kategorie, woerter in SCHLAGWOERTER:
        if any(w in t for w in woerter):
            return kategorie
    return "Sonstiges"


def braucht_genehmigung(text: str, kategorie: str) -> bool:
    t = text.lower()
    return kategorie == "Neuanschaffung" or any(w in t for w in GENEHMIGUNG_WOERTER)


def hoeher(a: str, b: str) -> str:
    """Die höhere von zwei Dringlichkeiten."""
    return max(a, b, key=DRINGLICHKEITEN.index)


def mindest_dringlichkeit(text: str, kategorie: str, mehrere_betroffen: bool) -> str:
    """Untergrenze, die keine KI unterschreiten darf."""
    t = text.lower()
    if mehrere_betroffen and (kategorie in ("Netzwerk & WLAN", "Zugang & Konto")
                              or any(w in t for w in AUSFALL_WOERTER)):
        return "Hoch"
    return "Niedrig"


def kurzfassung(text: str, max_laenge: int) -> str:
    """Fallback-Zusammenfassung: erster Satz, gekürzt."""
    t = " ".join(text.split())
    for ende in (". ", "! ", "? "):
        if ende in t:
            t = t.split(ende, 1)[0] + ende.strip()
            break
    return t if len(t) <= max_laenge else t[: max_laenge - 1].rstrip() + "…"
