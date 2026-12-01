from fastapi.testclient import TestClient

import main


client = TestClient(main.app)


def test_satyanarayan_katha_api_returns_complete_disclosed_demo():
    response = client.get("/api/puja-katha/satyanarayan")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "narration_demo_adaptation"
    assert payload["source_status"] == "not_primary_source_verified"
    assert payload["audio_mode"] == "browser_speech_synthesis"
    assert len(payload["chapters"]) == 5
    assert all(chapter["title_hi"].strip() for chapter in payload["chapters"])
    assert all(chapter["text_hi"].strip() for chapter in payload["chapters"])
    assert payload["note_hi"].strip()


def test_satyanarayan_katha_api_fails_closed_when_catalogue_is_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "PROJECT_ROOT", tmp_path)

    response = client.get("/api/puja-katha/satyanarayan")

    assert response.status_code == 503
    assert response.json()["detail"] == "Satyanarayan Katha demo is unavailable."
