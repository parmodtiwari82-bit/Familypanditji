# Customer accounts — implementation status

## Implemented API foundation

The first-party customer-account API is mounted at `/api/account`:

- `POST /register`: normalized unique email, minimum 12-character password, PBKDF2-HMAC-SHA256 password hash with per-account random salt, opaque bearer session.
- `POST /login`: verifies the password hash and creates a separate session.
- `GET /me`: returns the authenticated account profile.
- `POST /logout`: revokes only the current session.
- `DELETE /me`: permanently deletes the authenticated account after password confirmation. Foreign-key cascades remove that account's sessions and cloud morning-alarm data.
- `GET /morning-alarm` and `PUT /morning-alarm`: read and save account-private weekday playlists, named playlists and alarm settings.
- Session tokens are random, returned once, stored only as SHA-256 hashes, and expire after 30 days. Expired sessions are opportunistically purged when a new session is created.
- Passwords and session tokens are never returned by profile endpoints.

The browser UI supports registration/login/logout and manual upload/download of morning-alarm playlists. The bearer token is held in page memory only; refreshing the page requires signing in again. Playlist sync is manual and does not sync audio.

## Storage and deployment

Default database path: `/tmp/familypanditji/user_accounts.sqlite3`. This is ephemeral and is not suitable for production persistence. Set `USER_ACCOUNTS_DB` to a persistent writable path or managed database volume in deployment. Back up this database securely and restrict filesystem access.

## Not yet production-ready

- Email ownership verification and password reset/recovery are not implemented.
- Account deletion is available in the customer UI: the customer must re-enter the current password and confirm a permanent deletion prompt. The API deletes the account and cascades its sessions and cloud alarm data.
- The in-process IP throttle uses a 5-minute window and caps its in-memory IP-key table at 1,024 entries, pruning expired keys at capacity. It is still only a development guard: entries are process-local and may be evicted under pressure. Production must enforce shared registration/login rate limits at a trusted gateway.
- Production deployment must use HTTPS, persistent encrypted storage/backups, secret management, monitoring, and operational recovery procedures.
- No social login, MFA, family profiles, or admin account console.
- Browser sessions are bearer-token based, not HttpOnly-cookie based; do not store tokens in localStorage.

Do not claim that an email address is verified, that account deletion is exposed in the customer UI, or that cross-device playlist sync is automatic.
