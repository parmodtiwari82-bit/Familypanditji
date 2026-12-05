"""Minimal first-party customer accounts: PBKDF2 passwords and opaque revocable sessions.

Email ownership is NOT verified by this module. Production rollout also needs HTTPS,
shared persistent storage, email verification/recovery and shared rate limiting.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import time
import threading
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import APIRouter, Header, HTTPException, Request
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/account", tags=["customer accounts"])
DB_PATH = Path(os.getenv("USER_ACCOUNTS_DB", "/tmp/familypanditji/user_accounts.sqlite3")).expanduser()
SESSION_DAYS = 30
PBKDF2_ITERATIONS = 310_000
_EMAIL = re.compile(r"^[^\s@]{1,64}@[^\s@.]+(?:\.[^\s@.]+)+$")


class AccountCredentials(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=12, max_length=128)


class AccountDeletePayload(BaseModel):
    password: str = Field(min_length=12, max_length=128)


class AlarmDataPayload(BaseModel):
    weekday_playlists: dict[str, dict] = Field(default_factory=dict)
    personal_playlists: dict[str, dict] = Field(default_factory=dict)
    alarm_settings: dict = Field(default_factory=dict)


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys=ON")
    return connection


def _init_db():
    with _connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS customer_accounts (
            account_id TEXT PRIMARY KEY,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_salt BLOB NOT NULL,
            password_hash BLOB NOT NULL,
            created_at TEXT NOT NULL
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS customer_alarm_data (
            account_id TEXT PRIMARY KEY REFERENCES customer_accounts(account_id) ON DELETE CASCADE,
            payload_json TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS customer_sessions (
            token_hash TEXT PRIMARY KEY,
            account_id TEXT NOT NULL REFERENCES customer_accounts(account_id) ON DELETE CASCADE,
            expires_at TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")
        db.execute("CREATE INDEX IF NOT EXISTS idx_customer_sessions_account ON customer_sessions(account_id)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_customer_sessions_expiry ON customer_sessions(expires_at)")


_init_db()


def _normal_email(value: str) -> str:
    email = value.strip().lower()
    if not _EMAIL.fullmatch(email):
        raise HTTPException(status_code=422, detail="मान्य ईमेल पता दर्ज करें।")
    return email


def _password_hash(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)


def _new_session(db: sqlite3.Connection, account_id: str) -> str:
    token = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc)
    # Opportunistically remove expired bearer sessions whenever a new login is created.
    db.execute("DELETE FROM customer_sessions WHERE expires_at<=?", (now.isoformat(),))
    db.execute(
        "INSERT INTO customer_sessions(token_hash,account_id,expires_at,created_at) VALUES(?,?,?,?)",
        (hashlib.sha256(token.encode()).hexdigest(), account_id,
         (now + timedelta(days=SESSION_DAYS)).isoformat(), now.isoformat()),
    )
    return token


def _public_account(row: sqlite3.Row) -> dict:
    return {"id": row["account_id"], "email": row["email"], "email_verified": False,
            "created_at": row["created_at"]}


def _authenticated_session(authorization: str | None):
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not token or len(token) > 256:
        raise HTTPException(status_code=401, detail="लॉगिन आवश्यक है।")
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as db:
        row = db.execute(
            """SELECT a.account_id,a.email,a.created_at,s.token_hash
               FROM customer_sessions s JOIN customer_accounts a ON a.account_id=s.account_id
               WHERE s.token_hash=? AND s.expires_at>?""", (token_hash, now)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=401, detail="लॉगिन सत्र अमान्य या समाप्त है।")
    return row


@router.post("/register", status_code=201)
def register_account(payload: AccountCredentials, request: Request):
    email = _normal_email(payload.email)
    # Basic per-IP throttle; production must also enforce a shared gateway limit.
    client_ip = request.client.host if request.client else "unknown"
    _rate_limit("register:" + client_ip, limit=5)
    salt = secrets.token_bytes(16)
    digest = _password_hash(payload.password, salt)
    account_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    try:
        with _connect() as db:
            db.execute(
                "INSERT INTO customer_accounts(account_id,email,password_salt,password_hash,created_at) VALUES(?,?,?,?,?)",
                (account_id, email, salt, digest, now),
            )
            token = _new_session(db, account_id)
            row = db.execute("SELECT account_id,email,created_at FROM customer_accounts WHERE account_id=?", (account_id,)).fetchone()
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="इस ईमेल से खाता पहले से मौजूद है।") from None
    return {"access_token": token, "token_type": "bearer", "expires_in": SESSION_DAYS * 86400,
            "account": _public_account(row), "notice": "ईमेल सत्यापन अभी उपलब्ध नहीं है।"}


@router.post("/login")
def login_account(payload: AccountCredentials, request: Request):
    email = _normal_email(payload.email)
    client_ip = request.client.host if request.client else "unknown"
    _rate_limit("login:" + client_ip, limit=10)
    with _connect() as db:
        row = db.execute("SELECT * FROM customer_accounts WHERE email=?", (email,)).fetchone()
        # Perform a dummy PBKDF2 for unknown accounts to reduce account-enumeration timing differences.
        salt = row["password_salt"] if row else bytes(16)
        expected = row["password_hash"] if row else bytes(32)
        valid = hmac.compare_digest(_password_hash(payload.password, salt), expected)
        if not row or not valid:
            raise HTTPException(status_code=401, detail="ईमेल या पासवर्ड सही नहीं है।")
        token = _new_session(db, row["account_id"])
        account = _public_account(row)
    return {"access_token": token, "token_type": "bearer", "expires_in": SESSION_DAYS * 86400, "account": account}


@router.get("/me")
def current_account(authorization: str | None = Header(default=None)):
    row = _authenticated_session(authorization)
    return {"account": {"id": row["account_id"], "email": row["email"],
                        "email_verified": False, "created_at": row["created_at"]}}


@router.post("/logout", status_code=204)
def logout_account(authorization: str | None = Header(default=None)):
    row = _authenticated_session(authorization)
    with _connect() as db:
        db.execute("DELETE FROM customer_sessions WHERE token_hash=?", (row["token_hash"],))
    return None


@router.delete("/me", status_code=204)
def delete_customer_account(payload: AccountDeletePayload,
                             authorization: str | None = Header(default=None)):
    """Permanently delete the authenticated account and its playlists/sessions."""
    session = _authenticated_session(authorization)
    with _connect() as db:
        account = db.execute(
            "SELECT account_id,password_salt,password_hash FROM customer_accounts WHERE account_id=?",
            (session["account_id"],),
        ).fetchone()
        if account is None or not hmac.compare_digest(
            _password_hash(payload.password, account["password_salt"]), account["password_hash"]
        ):
            raise HTTPException(status_code=403, detail="खाता हटाने के लिए सही पासवर्ड दर्ज करें।")
        db.execute("DELETE FROM customer_accounts WHERE account_id=?", (session["account_id"],))
    return None


_rate_windows: dict[str, list[float]] = {}
_rate_windows_lock = threading.Lock()
_RATE_WINDOW_SECONDS = 300
_MAX_RATE_LIMIT_KEYS = 1024


def _rate_limit(key: str, limit: int):
    now = time.monotonic()
    with _rate_windows_lock:
        recent = [stamp for stamp in _rate_windows.get(key, [])
                  if now - stamp < _RATE_WINDOW_SECONDS]
        if len(recent) >= limit:
            _rate_windows[key] = recent
            raise HTTPException(status_code=429, detail="बहुत अधिक प्रयास हुए। कुछ मिनट बाद पुनः प्रयास करें।")

        # Bound memory when clients rotate source IPs. Expired entries are
        # swept only at the threshold, avoiding a full dictionary scan per request.
        if key not in _rate_windows and len(_rate_windows) >= _MAX_RATE_LIMIT_KEYS:
            expired = [
                old_key for old_key, stamps in _rate_windows.items()
                if not stamps or now - max(stamps) >= _RATE_WINDOW_SECONDS
            ]
            for old_key in expired:
                _rate_windows.pop(old_key, None)
            if len(_rate_windows) >= _MAX_RATE_LIMIT_KEYS:
                _rate_windows.pop(next(iter(_rate_windows)))
        recent.append(now)
        _rate_windows[key] = recent



def _validate_alarm_data(payload: AlarmDataPayload) -> dict:
    import json
    valid_day_keys = {str(i) for i in range(7)}
    if set(payload.weekday_playlists) - valid_day_keys:
        raise HTTPException(status_code=422, detail="दिनवार सूची में गलत दिन है।")
    if len(payload.personal_playlists) > 100:
        raise HTTPException(status_code=422, detail="अधिकतम 100 निजी सूचियाँ सेव की जा सकती हैं।")
    clean_days = {}
    for day, entry in payload.weekday_playlists.items():
        if not isinstance(entry, dict) or not isinstance(entry.get("item_ids"), list) or len(entry["item_ids"]) > 100:
            raise HTTPException(status_code=422, detail="दिनवार प्लेलिस्ट का प्रारूप गलत है।")
        if any(not isinstance(item, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", item) for item in entry["item_ids"]):
            raise HTTPException(status_code=422, detail="प्लेलिस्ट में अमान्य सामग्री ID है।")
        name = entry.get("name", "मेरी सुबह की साधना")
        if not isinstance(name, str) or len(name) > 60:
            raise HTTPException(status_code=422, detail="प्लेलिस्ट का नाम अधिकतम 60 अक्षर का हो सकता है।")
        clean_days[day] = {"name": name, "item_ids": entry["item_ids"]}
    clean_library = {}
    for name, entry in payload.personal_playlists.items():
        if not isinstance(name, str) or not name.strip() or len(name) > 60 or name in {"__proto__", "prototype", "constructor"}:
            raise HTTPException(status_code=422, detail="निजी सूची का नाम अमान्य है।")
        if not isinstance(entry, dict) or not isinstance(entry.get("item_ids"), list) or len(entry["item_ids"]) > 100:
            raise HTTPException(status_code=422, detail="निजी सूची का प्रारूप गलत है।")
        if any(not isinstance(item, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", item) for item in entry["item_ids"]):
            raise HTTPException(status_code=422, detail="निजी सूची में अमान्य सामग्री ID है।")
        clean_library[name] = {"item_ids": entry["item_ids"]}
    settings = payload.alarm_settings
    if settings and (set(settings) - {"enabled", "time"} or not isinstance(settings.get("enabled"), bool)
                     or not isinstance(settings.get("time"), str)
                     or not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", settings["time"])):
        raise HTTPException(status_code=422, detail="अलार्म सेटिंग का प्रारूप गलत है।")
    if len(json.dumps({"weekday_playlists": clean_days, "personal_playlists": clean_library,
                       "alarm_settings": settings}, ensure_ascii=False)) > 100_000:
        raise HTTPException(status_code=413, detail="बैकअप डेटा 100 KB से बड़ा है।")
    return {"weekday_playlists": clean_days, "personal_playlists": clean_library,
            "alarm_settings": settings}


@router.get("/morning-alarm")
def get_customer_alarm_data(authorization: str | None = Header(default=None)):
    import json
    account = _authenticated_session(authorization)
    with _connect() as db:
        row = db.execute("SELECT payload_json,updated_at FROM customer_alarm_data WHERE account_id=?",
                         (account["account_id"],)).fetchone()
    if row is None:
        return {"weekday_playlists": {}, "personal_playlists": {}, "alarm_settings": {},
                "updated_at": None, "has_saved_data": False}
    return {**json.loads(row["payload_json"]), "updated_at": row["updated_at"], "has_saved_data": True}


@router.put("/morning-alarm")
def save_customer_alarm_data(payload: AlarmDataPayload,
                             authorization: str | None = Header(default=None)):
    import json
    account = _authenticated_session(authorization)
    clean = _validate_alarm_data(payload)
    encoded = json.dumps(clean, ensure_ascii=False, separators=(",", ":"))
    updated = datetime.now(timezone.utc).isoformat()
    with _connect() as db:
        db.execute("""INSERT INTO customer_alarm_data(account_id,payload_json,updated_at)
                      VALUES(?,?,?) ON CONFLICT(account_id) DO UPDATE SET
                      payload_json=excluded.payload_json,updated_at=excluded.updated_at""",
                   (account["account_id"], encoded, updated))
    return {"saved": True, "updated_at": updated}
