# Customer accounts — implementation status

## Implemented API foundation

The first customer-account API is mounted at `/api/account`:

- `POST /register`: normalized unique email, minimum 12-character password, PBKDF2-HMAC-SHA256 password hash with per-account random salt, opaque bearer session.
- `POST /login`: verifies the password hash and creates a separate session.
- `GET /me`: returns the authenticated account profile.
- `POST /logout`: revokes only the current session.
- Session tokens are random, returned once, stored only as SHA-256 hashes, and expire after 30 days.
- SQLite tables use foreign keys; deleting an account cascades to its sessions.
- Passwords and session tokens are never returned by profile endpoints.

Default database path: `/tmp/familypanditji/user_accounts.sqlite3` (ephemeral and not suitable for production persistence). Set `USER_ACCOUNTS_DB` to a persistent writable path or managed database volume in deployment. Back up this database securely and restrict filesystem access.

## Not yet production-ready

This is an API foundation, not a complete customer identity service:

- Email ownership verification and password reset/recovery are not implemented.
- No customer-facing registration/login screens or secure browser token lifecycle are connected yet.
- No customer playlist or alarm schedule is stored against an account yet; current playlist editing remains device-local.
- The in-process IP throttle is only a development guard. Production must enforce shared registration/login rate limits at a trusted gateway.
- Production deployment must use HTTPS, persistent encrypted storage/backups, secret management, monitoring, and an operational account-deletion workflow.
- No social login, MFA, family profiles, or admin account console.

Do not claim that an email address is verified or that cross-device playlist sync is available until those features and their tests are delivered.
