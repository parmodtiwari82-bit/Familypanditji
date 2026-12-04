from fastapi.testclient import TestClient

import main
import user_accounts


def test_customer_register_login_me_and_logout_are_scoped_to_opaque_sessions(tmp_path, monkeypatch):
    monkeypatch.setattr(user_accounts, "DB_PATH", tmp_path / "accounts.sqlite3")
    user_accounts._init_db()
    client = TestClient(main.app)

    registered = client.post("/api/account/register", json={
        "email": "  Test.User@example.com ",
        "password": "a-strong-password-123",
    })
    assert registered.status_code == 201
    payload = registered.json()
    assert payload["token_type"] == "bearer"
    assert payload["expires_in"] == 30 * 86400
    assert payload["account"]["email"] == "test.user@example.com"
    assert payload["account"]["email_verified"] is False
    assert "password" not in payload["account"]
    token = payload["access_token"]
    assert len(token) >= 32

    me = client.get("/api/account/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["account"]["id"] == payload["account"]["id"]

    duplicate = client.post("/api/account/register", json={
        "email": "test.user@example.com", "password": "a-strong-password-123"
    })
    assert duplicate.status_code == 409

    bad_login = client.post("/api/account/login", json={
        "email": "test.user@example.com", "password": "wrong-password-123"
    })
    assert bad_login.status_code == 401

    login = client.post("/api/account/login", json={
        "email": "TEST.USER@example.com", "password": "a-strong-password-123"
    })
    assert login.status_code == 200
    second_token = login.json()["access_token"]
    assert second_token != token

    logout = client.post("/api/account/logout", headers={"Authorization": f"Bearer {token}"})
    assert logout.status_code == 204
    assert client.get("/api/account/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401
    assert client.get("/api/account/me", headers={"Authorization": f"Bearer {second_token}"}).status_code == 200


def test_customer_account_rejects_weak_password_and_invalid_email():
    client = TestClient(main.app)
    weak = client.post("/api/account/register", json={
        "email": "valid@example.com", "password": "short"
    })
    assert weak.status_code == 422
    invalid_email = client.post("/api/account/register", json={
        "email": "not-an-email", "password": "a-strong-password-123"
    })
    assert invalid_email.status_code == 422
