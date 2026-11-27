"""Prüft, dass Flow-Entwurf, Schema und Python-Regeln zusammenpassen."""
import json

from conftest import WURZEL
from it_anfragen.konfiguration import DRINGLICHKEITEN, KATEGORIEN, MIN_SICHERHEIT

FLOW = json.loads((WURZEL / "flow" / "definition.json").read_text(encoding="utf-8"))
SCHEMA = json.loads((WURZEL / "flow" / "ki-antwort.schema.json").read_text(encoding="utf-8"))


def alle_aktionen(aktionen):
    for name, a in aktionen.items():
        yield name, a
        for zweig in ("actions",):
            if zweig in a:
                yield from alle_aktionen(a[zweig])
        if "else" in a:
            yield from alle_aktionen(a["else"]["actions"])
        for fall in a.get("cases", {}).values():
            yield from alle_aktionen(fall["actions"])


def test_schema_kategorien_wie_python():
    assert SCHEMA["properties"]["kategorie"]["enum"] == KATEGORIEN
    assert SCHEMA["properties"]["dringlichkeit"]["enum"] == DRINGLICHKEITEN


def test_flow_parse_json_nutzt_dasselbe_schema():
    aktionen = dict(alle_aktionen(FLOW["definition"]["actions"]))
    assert aktionen["KI-Antwort_pruefen"]["inputs"]["schema"] == SCHEMA


def test_run_after_verweist_nur_auf_existierende_aktionen():
    aktionen = dict(alle_aktionen(FLOW["definition"]["actions"]))
    for name, a in aktionen.items():
        for vorgaenger in a.get("runAfter", {}):
            assert vorgaenger in aktionen, f"{name} wartet auf unbekannte Aktion {vorgaenger}"


def test_fallback_laeuft_wenn_pruefung_fehlschlaegt():
    aktionen = dict(alle_aktionen(FLOW["definition"]["actions"]))
    run_after = aktionen["Fallback_Regeln"]["runAfter"]["KI-Antwort_pruefen"]
    assert "Failed" in run_after


def test_schwelle_im_flow_wie_python():
    text = json.dumps(FLOW)
    assert str(MIN_SICHERHEIT) in text


def test_definition_ist_aktuell():
    """definition.json muss aus den aktuellen Regeln erzeugt sein."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("erzeugen", WURZEL / "werkzeuge" / "flow_definition_erzeugen.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    assert modul.baue() == FLOW, "Bitte python werkzeuge/flow_definition_erzeugen.py ausführen"
