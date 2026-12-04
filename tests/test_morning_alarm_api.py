from fastapi.testclient import TestClient

import main


client = TestClient(main.app)


def test_morning_alarm_catalogue_exposes_aarti_and_chapter_choices_without_claiming_playback():
    response = client.get("/api/morning-alarm/catalogue", params={"language": "hi"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["feature_id"] == "pandit-ji-morning-alarm"
    assert payload["playback_available"] is False
    assert payload["schedule_api_available"] is False
    assert payload["native_alarm_required"] is True
    assert {"aarti_only", "chapter_only", "aarti_and_chapter", "daily_rotation", "custom_sequence"} <= set(payload["playlist_modes"])

    items = {item["id"]: item for item in payload["items"]}
    for item_id in ("ganesh-aarti", "shiv-aarti", "hanuman-aarti", "durga-aarti", "krishna-aarti"):
        assert items[item_id]["content_type"] == "aarti"
        assert items[item_id]["audio_status"] == "not_available"
        assert items[item_id]["rights_status"] == "pending_verification"
    for item_id, chapter in (("gita-chapter-12", 12), ("gita-chapter-15", 15)):
        assert items[item_id]["content_type"] == "scripture_chapter"
        assert items[item_id]["chapter"] == chapter
        assert items[item_id]["audio_status"] == "not_available"


def test_morning_alarm_catalogue_filters_items_by_supported_language():
    hindi = client.get("/api/morning-alarm/catalogue", params={"language": "hi"})
    english = client.get("/api/morning-alarm/catalogue", params={"language": "en"})
    sanskrit = client.get("/api/morning-alarm/catalogue", params={"language": "sa"})

    assert hindi.status_code == english.status_code == sanskrit.status_code == 200
    assert all("hi" in item["available_languages"] for item in hindi.json()["items"])
    assert all("en" in item["available_languages"] for item in english.json()["items"])
    assert all("sa" in item["available_languages"] for item in sanskrit.json()["items"])
    assert len(hindi.json()["items"]) > len(english.json()["items"])


def test_morning_alarm_catalogue_rejects_unsupported_language():
    response = client.get("/api/morning-alarm/catalogue", params={"language": "fr"})
    assert response.status_code == 422


def test_morning_alarm_catalogue_fails_closed_when_catalogue_is_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "PROJECT_ROOT", tmp_path)

    response = client.get("/api/morning-alarm/catalogue")

    assert response.status_code == 503
    assert response.json()["detail"] == "Morning alarm catalogue is unavailable."



def test_lakshmi_mantras_aarti_and_friday_rotation_are_in_catalogue():
    response = client.get("/api/morning-alarm/catalogue", params={"language": "hi"})

    assert response.status_code == 200
    payload = response.json()
    items = {item["id"]: item for item in payload["items"]}

    for item_id in ("lakshmi-beej-mantra", "mahalakshmi-mantra", "lakshmi-gayatri-mantra"):
        assert items[item_id]["content_type"] == "mantra"
        assert items[item_id]["deity"] == "Lakshmi"
        assert items[item_id]["audio_status"] == "not_available"
        assert items[item_id]["rights_status"] == "pending_verification"

    assert items["lakshmi-aarti"]["content_type"] == "aarti"
    assert items["lakshmi-aarti"]["deity"] == "Lakshmi"

    friday = next(day for day in payload["default_weekly_rotation"] if day["weekday"] == 5)
    assert friday["day_hi"] == "शुक्रवार"
    assert {"lakshmi-beej-mantra", "mahalakshmi-mantra", "lakshmi-aarti"} <= set(friday["item_ids"])


def test_default_weekly_rotation_and_customer_playlist_customization_are_declared():
    response = client.get("/api/morning-alarm/catalogue", params={"language": "hi"})

    assert response.status_code == 200
    payload = response.json()
    assert [day["weekday"] for day in payload["default_weekly_rotation"]] == list(range(7))
    customization = payload["customer_playlist_customization"]
    assert customization["allow_create_multiple"] is True
    assert customization["allow_add_remove_reorder_items"] is True
    assert customization["allow_assign_playlist_by_weekday"] is True
    assert customization["backend_api_implemented"] is False
