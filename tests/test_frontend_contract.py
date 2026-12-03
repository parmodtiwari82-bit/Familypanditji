from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_advanced_jyotish_uses_same_selected_engine_as_birth_chart():
    html = ((ROOT / "index.html").read_text(encoding="utf-8") + "\\n" + (ROOT / "app.js").read_text(encoding="utf-8"))
    advanced_handler = html.split("document.getElementById('advancedJyotishButton')", 1)[1]
    assert "engine:document.getElementById('kEngine').value" in advanced_handler
    assert "fetch('/api/jyotish/advanced'" in advanced_handler


def test_panchang_ui_discloses_engine_accuracy_and_missing_transition_times():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "data.engine?.note_hi" in html
    assert "data.sunrise_sunset_status" in html
    assert "इस इंजन मोड में उपलब्ध नहीं" in html
    assert "Skyfield + स्थानीय फ़ाइल आवश्यक" in html


def test_indian_city_presets_fill_panchang_and_birth_coordinates_without_gps():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "INDIA_CITY_PRESETS" in html
    assert "bindCityPreset('pCity','pLat','pLon')" in html
    assert "bindCityPreset('kCity','kLat','kLon')" in html
    assert "कानपुर / Kanpur" in html
    assert "लखनऊ / Lucknow" in html
    assert "कोई GPS permission नहीं ली जाती" in html


def test_city_preset_coordinates_remain_editable_after_selection():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert 'id="pLat" type="number"' in html
    assert 'id="pLon" type="number"' in html
    assert 'id="kLat" type="number"' in html
    assert 'id="kLon" type="number"' in html


def test_local_backup_includes_puja_samagri_checklists():
    frontend = (Path(__file__).resolve().parent.parent / "index.html").read_text(encoding="utf-8")
    assert "familyPanditSamagri:" in frontend
    assert "(?:familyPanditPuja|familyPanditSamagri)" in frontend
    assert "loadPujaSamagri();" in frontend


def test_puja_samagri_english_localizes_notes_quantities_and_status():
    import json

    data = json.loads((ROOT / "data" / "puja_samagri.json").read_text(encoding="utf-8"))
    assert all(entry.get("tradition_note_en") for entry in data["items"])
    assert all(
        item.get("quantity_hint_en")
        for entry in data["items"]
        for item in entry["items"]
    )
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "entry.tradition_note_en" in html
    assert "material.quantity_hint_en" in html
    assert "Prepared: " in html
    assert "' • optional'" in html



def test_frontend_literal_dom_references_resolve_to_unique_elements():
    """Catch broken UI wiring when a referenced element is renamed or removed."""
    import re
    from collections import Counter

    html = (ROOT / "index.html").read_text(encoding="utf-8")
    declared_ids = re.findall(r'\bid=["\']([^"\']+)["\']', html)
    counts = Counter(declared_ids)
    duplicates = sorted(element_id for element_id, count in counts.items() if count > 1)
    assert not duplicates, f"Duplicate HTML element IDs: {duplicates}"

    referenced_ids = set(
        re.findall(r"""getElementById\(["']([^"']+)["']\)""", html)
    )
    missing = sorted(referenced_ids - set(declared_ids))
    assert not missing, f"JavaScript references missing HTML element IDs: {missing}"
