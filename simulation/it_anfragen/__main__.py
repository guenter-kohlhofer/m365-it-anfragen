"""Spielt die Testanfragen durch: python -m it_anfragen ../testdaten/anfragen.json"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from .triage import Anfrage, verarbeite


def main(pfad: str) -> None:
    faelle = json.loads(Path(pfad).read_text(encoding="utf-8"))
    for fall in faelle:
        anfrage = Anfrage(**fall["anfrage"])
        e = verarbeite(anfrage, fall.get("ki_antwort"))
        print(f"[{fall['id']}] {e.titel}")
        print(f"    {e.kategorie} | {e.dringlichkeit} | Status: {e.status} | Quelle: {e.quelle}")
        if e.genehmigung_noetig:
            print(f"    Genehmigung: {e.genehmiger}")
        for h in e.hinweise:
            print(f"    Hinweis: {h}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "testdaten/anfragen.json")
