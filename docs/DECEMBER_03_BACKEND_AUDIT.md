# 3 December 2026 — Backend/API Audit

## Scope and evidence

This is a repository-level audit of the `feat/digital-pandit-operating-model` branch as inspected on 3 December 2026. It is not a production penetration test, device test, or deployment verification.

- Pull request: #94; currently open and marked draft.
- Audited head: `a87e61b3b53322fa17b75eb4c2351fe76726a2ef`.
- GitHub Actions run for that head: `Backend tests`, completed successfully.
- Jobs reported successful: `test` and `container-build`.

## Verified safeguards already present

1. `/api/ask` has a configurable request limit (default 20 requests per 60 seconds), returns HTTP 429 and a `Retry-After` header when exceeded.
2. Automated tests cover the 429 response, retry header, and the fact that the question limit does not block unrelated health routes.
3. Runtime configuration validation rejects wildcard CORS origins in production and requires the configured production AI base URL to use HTTPS.
4. CORS is configured without credential sharing; methods and headers are explicitly listed.
5. Baseline response headers include `X-Content-Type-Options`, `X-Frame-Options`, CSP, Referrer-Policy and Permissions-Policy.
6. Admin routes use a deployment-managed bearer token; the guard rejects missing/short configured secrets and invalid supplied tokens.
7. The AI question fallback was broadened to human-life questions and explicitly avoids inventing unsupported answers.

## Remaining risks / release blockers

- The current rate limiter stores counters in process memory. The code itself notes that multiple workers/replicas need a shared gateway or shared store. A production deployment must enforce a shared limit at the edge or replace this with a shared backend.
- The CSP currently permits `'unsafe-inline'` for scripts and styles. Before production, remove inline script allowances where possible (or use nonces/hashes) and validate the complete UI still works.
- CORS safety depends on the actual production `ALLOWED_ORIGINS` value; the repository cannot prove the deployed value.
- A passing backend test and container-build workflow does not prove HTTPS, secrets, gateway limits, database durability, backups, monitoring, mobile-device behavior, or production security.
- PR #94 is still draft/open and has not been merged.

## Follow-up implementation completed on 3 December

- Added `RATE_LIMIT_SHARED_ENFORCED` as an explicit deployment setting.
- Production startup now fails closed unless `RATE_LIMIT_SHARED_ENFORCED=true` is set, in addition to explicit CORS and HTTPS AI endpoint requirements.
- Added a regression test proving production configuration is rejected when this setting is absent and accepted when explicitly enabled.
- This is a deployment guard, **not** a shared limiter implementation: the hosting gateway/shared store must actually enforce a cross-worker limit before the flag is enabled. Do not set it merely to bypass startup validation.

## Remaining implementation priorities

1. Trace every public API route and classify public, private, and admin-only access.
2. Confirm request-size and input-validation limits for costly endpoints and uploads.
3. Configure and verify an actual shared gateway/store rate limit; only then set `RATE_LIMIT_SHARED_ENFORCED=true`.
4. Tighten CSP without breaking the app; add regression tests for the final policy.
5. Add/verify security tests for admin authorization, CORS production configuration, response headers, and error responses.
6. Re-run the full test and container workflow on the resulting exact commit.

## Completion status

The repository audit and findings are recorded. The existing backend safeguards and latest workflow result are verified as above. Production deployment settings, shared rate limiting, CSP tightening, external security review, and end-to-end production checks remain open. Do not describe the application as production-ready until those gates are closed.
