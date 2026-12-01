import json
from pathlib import Path


def test_panchang_module_catalogue_discloses_current_jpl_capabilities_and_limits():
    root = Path(__file__).resolve().parents[1]
    payload = json.loads((root / "data" / "ecosystem_modules.json").read_text(encoding="utf-8"))
    module = next(item for item in payload["modules"] if item["id"] == "panchang")
    assert "JPL DE440s" in module["description"]
    assert "अंग-समाप्ति समय" in module["description"]
    assert "मुहूर्त engine अभी उपलब्ध नहीं" in module["description"]


def test_jyotish_module_catalogue_discloses_vargas_dasha_and_validation_limits():
    root = Path(__file__).resolve().parents[1]
    payload = json.loads((root / "data" / "ecosystem_modules.json").read_text(encoding="utf-8"))
    module = next(item for item in payload["modules"] if item["id"] == "jyotish")
    for feature in ("D2/D3/D7/D9/D10/D12", "महादशा-अंतरदशा-प्रत्यंतरदशा", "JPL DE440s"):
        assert feature in module["description"]
    assert "विशेषज्ञ सत्यापन बाकी" in module["description"]


def test_panchang_module_catalogue_discloses_jpl_transition_method_and_convention_limit():
    root = Path(__file__).resolve().parents[1]
    payload = json.loads((root / "data" / "ecosystem_modules.json").read_text(encoding="utf-8"))
    module = next(item for item in payload["modules"] if item["id"] == "panchang")
    assert "10-minute scan + binary search" in module["description"]
    assert "approximate Lahiri" in module["description"]


def test_satyanarayan_katha_demo_discloses_adaptation_and_browser_speech():
    root = Path(__file__).resolve().parents[1]
    payload = json.loads((root / "data" / "satyanarayan_katha_demo.json").read_text(encoding="utf-8"))
    assert payload["status"] == "narration_demo_adaptation"
    assert payload["source_status"] == "not_primary_source_verified"
    assert payload["audio_mode"] == "browser_speech_synthesis"
    assert len(payload["chapters"]) == 5
    assert all(chapter.get("text_hi", "").strip() for chapter in payload["chapters"])
    assert payload.get("note_hi", "").strip()


def test_satyanarayan_katha_demo_never_claims_prerecorded_verified_audio():
    root = Path(__file__).resolve().parents[1]
    payload = json.loads((root / "data" / "satyanarayan_katha_demo.json").read_text(encoding="utf-8"))
    assert payload["audio_mode"] != "prerecorded_audio"
    assert payload["source_status"] != "primary_source_verified"
