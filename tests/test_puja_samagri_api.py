from fastapi.testclient import TestClient

import main


client = TestClient(main.app)


def test_satyanarayan_samagri_api_returns_tradition_qualified_checklist():
    response = client.get("/api/puja-samagri/satyanarayan-katha")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "starter_checklists_tradition_dependent"
    checklist = payload["checklist"]
    assert checklist["id"] == "satyanarayan-katha"
    assert checklist["title_hi"] == "श्री सत्यनारायण कथा"
    assert checklist["tradition_note_hi"].strip()
    assert checklist["items"]
    assert all(item.get("name_hi", "").strip() for item in checklist["items"])
    assert all(isinstance(item.get("optional"), bool) for item in checklist["items"])


def test_samagri_search_filters_by_category_and_preserves_tradition_note():
    response = client.get("/api/puja-samagri", params={"category": "katha"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["count"] >= 1
    assert payload["note_hi"].strip()
    assert all(item["category"] == "katha" for item in payload["checklists"])


def test_samagri_api_fails_closed_when_catalogue_is_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "PROJECT_ROOT", tmp_path)

    response = client.get("/api/puja-samagri")

    assert response.status_code == 503
    assert response.json()["detail"] == "Puja samagri catalogue is unavailable."
