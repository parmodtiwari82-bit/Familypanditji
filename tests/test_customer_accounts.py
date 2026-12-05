from fastapi.testclient import TestClient

import main
import user_accounts


def test_customer_register_login_me_and_logout_are_scoped_to_opaque_sessions(tmp_path, monkeypatch):
    monkeypatch.setattr(user_accounts, "DB_PATH", tmp_path / "accounts.sqlite3")
    user_accounts._rate_windows.clear()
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


def test_morning_alarm_data_is_private_to_authenticated_customer(tmp_path, monkeypatch):
    monkeypatch.setattr(user_accounts, "DB_PATH", tmp_path / "accounts.sqlite3")
    user_accounts._init_db()
    client = TestClient(main.app)

    def register(email):
        response = client.post("/api/account/register", json={
            "email": email, "password": "a-strong-password-123"
        })
        assert response.status_code == 201
        return response.json()["access_token"]

    first = register("first@example.com")
    second = register("second@example.com")
    first_data = {
        "weekday_playlists": {"5": {"name": "शुक्रवार लक्ष्मी", "item_ids": ["lakshmi-beej", "lakshmi-aarti"]}},
        "personal_playlists": {"मेरी पूजा": {"item_ids": ["gayatri-mantra"]}},
        "alarm_settings": {"enabled": True, "time": "06:15"},
    }
    saved = client.put("/api/account/morning-alarm", json=first_data,
                       headers={"Authorization": f"Bearer {first}"})
    assert saved.status_code == 200
    assert saved.json()["saved"] is True

    own = client.get("/api/account/morning-alarm", headers={"Authorization": f"Bearer {first}"})
    other = client.get("/api/account/morning-alarm", headers={"Authorization": f"Bearer {second}"})
    assert own.status_code == 200
    assert own.json()["weekday_playlists"] == first_data["weekday_playlists"]
    assert own.json()["alarm_settings"] == first_data["alarm_settings"]
    assert other.status_code == 200
    assert other.json()["has_saved_data"] is False
    assert other.json()["weekday_playlists"] == {}

    invalid = {**first_data, "weekday_playlists": {"7": {"name": "गलत", "item_ids": []}}}
    rejected = client.put("/api/account/morning-alarm", json=invalid,
                          headers={"Authorization": f"Bearer {first}"})
    assert rejected.status_code == 422


def test_morning_alarm_cloud_data_requires_login():
    client = TestClient(main.app)
    assert client.get("/api/account/morning-alarm").status_code == 401
    assert client.put("/api/account/morning-alarm", json={}).status_code == 401



def test_customer_can_delete_account_only_after_password_confirmation(tmp_path, monkeypatch):
    monkeypatch.setattr(user_accounts, "DB_PATH", tmp_path / "accounts.sqlite3")
    user_accounts._init_db()
    client = TestClient(main.app)
    registered = client.post("/api/account/register", json={
        "email": "delete-me@example.com", "password": "a-strong-password-123"
    })
    token = registered.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    client.put("/api/account/morning-alarm", headers=headers, json={
        "weekday_playlists": {"5": {"name": "शुक्रवार", "item_ids": ["lakshmi-aarti"]}}
    })

    denied = client.request("DELETE", "/api/account/me", headers=headers,
                            json={"password": "wrong-password-123"})
    assert denied.status_code == 403
    assert client.get("/api/account/me", headers=headers).status_code == 200
    assert client.get("/api/account/morning-alarm", headers=headers).json()["has_saved_data"] is True

    deleted = client.request("DELETE", "/api/account/me", headers=headers,
                             json={"password": "a-strong-password-123"})
    assert deleted.status_code == 204
    assert client.get("/api/account/me", headers=headers).status_code == 401
    assert client.get("/api/account/morning-alarm", headers=headers).status_code == 401
    with user_accounts._connect() as db:
        assert db.execute("SELECT COUNT(*) FROM customer_accounts").fetchone()[0] == 0
        assert db.execute("SELECT COUNT(*) FROM customer_alarm_data").fetchone()[0] == 0
        assert db.execute("SELECT COUNT(*) FROM customer_sessions").fetchone()[0] == 0



def test_new_login_purges_expired_sessions(tmp_path, monkeypatch):
    import hashlib
    from datetime import datetime, timedelta, timezone

    monkeypatch.setattr(user_accounts, "DB_PATH", tmp_path / "accounts.sqlite3")
    user_accounts._rate_windows.clear()
    user_accounts._init_db()
    client = TestClient(main.app)
    registered = client.post("/api/account/register", json={
        "email": "expiry@example.com", "password": "a-strong-password-123"
    })
    assert registered.status_code == 201
    old_token = registered.json()["access_token"]
    old_hash = hashlib.sha256(old_token.encode()).hexdigest()

    with user_accounts._connect() as db:
        db.execute(
            "UPDATE customer_sessions SET expires_at=? WHERE token_hash=?",
            ((datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat(), old_hash),
        )
        assert db.execute(
            "SELECT 1 FROM customer_sessions WHERE token_hash=?", (old_hash,)
        ).fetchone()

    login = client.post("/api/account/login", json={
        "email": "expiry@example.com", "password": "a-strong-password-123"
    })
    assert login.status_code == 200
    with user_accounts._connect() as db:
        assert db.execute(
            "SELECT 1 FROM customer_sessions WHERE token_hash=?", (old_hash,)
        ).fetchone() is None


def test_account_rate_limit_sweeps_expired_keys_when_capacity_is_reached(monkeypatch):
    user_accounts._rate_windows.clear()
    monkeypatch.setattr(user_accounts.time, "monotonic", lambda: 1000.0)
    user_accounts._rate_windows.update({
        f"old:{index}": [100.0] for index in range(user_accounts._MAX_RATE_LIMIT_KEYS)
    })

    user_accounts._rate_limit("new:client", limit=5)

    assert "new:client" in user_accounts._rate_windows
    assert len(user_accounts._rate_windows) == 1


def test_account_rate_limit_caps_active_ip_keys(monkeypatch):
    user_accounts._rate_windows.clear()
    monkeypatch.setattr(user_accounts.time, "monotonic", lambda: 1000.0)
    user_accounts._rate_windows.update({
        f"active:{index}": [999.0] for index in range(user_accounts._MAX_RATE_LIMIT_KEYS)
    })

    user_accounts._rate_limit("new:client", limit=5)

    assert len(user_accounts._rate_windows) == user_accounts._MAX_RATE_LIMIT_KEYS
    assert "new:client" in user_accounts._rate_windows
    assert "active:0" not in user_accounts._rate_windows


def test_account_rate_limit_rejects_excess_attempts_then_allows_after_window(monkeypatch):
    user_accounts._rate_windows.clear()
    clock = {"now": 1000.0}
    monkeypatch.setattr(user_accounts.time, "monotonic", lambda: clock["now"])

    for _ in range(5):
        user_accounts._rate_limit("login:test-client", limit=5)

    from fastapi import HTTPException
    import pytest
    with pytest.raises(HTTPException) as blocked:
        user_accounts._rate_limit("login:test-client", limit=5)
    assert blocked.value.status_code == 429

    clock["now"] += user_accounts._RATE_WINDOW_SECONDS + 1
    user_accounts._rate_limit("login:test-client", limit=5)
    assert user_accounts._rate_windows["login:test-client"] == [clock["now"]]


def test_customer_account_cross_origin_preflight_allows_playlist_sync_and_deletion():
    client = TestClient(main.app)
    origin = "https://family-pandit.example"

    for path, method in (
        ("/api/account/morning-alarm", "PUT"),
        ("/api/account/me", "DELETE"),
    ):
        response = client.options(path, headers={
            "Origin": origin,
            "Access-Control-Request-Method": method,
            "Access-Control-Request-Headers": "authorization,content-type",
        })
        assert response.status_code == 200
        assert response.headers["access-control-allow-origin"] in {"*", origin}
        allowed_methods = response.headers["access-control-allow-methods"]
        assert method in allowed_methods
