# 3 December 2026 — Backend/API Audit

## Scope and evidence

This is a repository-level audit of the `feat/digital-pandit-operating-model` branch as inspected on 3 December 2026. It is not a production penetration test, device test, or deployment verification.

- Pull request: #94; currently open and marked draft.
- Initial audit snapshot: `a87e61b3b53322fa17b75eb4c2351fe76726a2ef`.
- Latest follow-up snapshot: `fbaf65481279ba530b7ffda81b1eac10f5975311` before the configuration-validation commits recorded below.
- The earlier successful workflow belongs to the initial snapshot only; it must not be treated as validation of later commits. The latest follow-up head had no matching `pull_request` workflow run when checked.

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
- The HTML application script was extracted to same-origin `/app.js` and the script CSP is now `script-src 'self'`; `style-src` still permits `'unsafe-inline'`. Review whether inline styles can be removed or safely nonce/hash-protected before production.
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


## API access-control and upload hardening follow-up

A route inventory was reviewed in `backend/main.py`:

- Public read-only routes: health/readiness, trust/release status, temple and verified-pandit catalogues, astronomy/panchang/Jyotish calculations, scripture integrity/search, subscription and morning-alarm catalogues, puja/katha/samagri/guides, samskaras, mantras, knowledge and general search.
- Public write route: `POST /api/pandit-applications`; it requires privacy consent, stores applications as private/unverified, and has a per-process limit of 3 submissions per 10 minutes per client IP.
- Admin-only routes: pending pandit applications and profile create/verify/reject/erase/suspend/status, content review queue, and review-event history. These call the constant-time bearer-token guard.
- Acharya-only route: `POST /api/admin/reviews`; it requires a separately configured reviewer token plus reviewer identity and qualification metadata.
- Nadi scan intake: disabled by default; when enabled it requires admin bearer authentication and explicit contributor consent. It is not publicly retrievable or indexed.

Follow-up code hardening:
- Nadi scan intake now uses the shared admin authorization helper, including case-insensitive Bearer scheme handling and minimum token length.
- Upload bytes are streamed directly to a generated private file path; the handler rejects an excessive declared Content-Length early and also enforces the byte ceiling while streaming, rather than buffering the entire request in memory.
- JPEG, PNG, TIFF and PDF uploads must also match their declared file signatures; mismatches are rejected and partial files removed. This is a basic format check, not malware scanning or full parser validation.
- Empty and oversized uploads remove partial files; metadata is written only after the complete scan is accepted.
- Regression tests cover successful private staging, oversized body rejection, missing admin authentication, missing contributor consent, and no partial files after rejection.

Remaining deployment-level checks:
- Confirm reverse-proxy request-body limits and timeouts are at least as strict as the application limit.
- Confirm public routes are protected by edge-level abuse controls where expensive calculations or search could be abused.
- The current in-process limits are not shared across workers; production remains blocked until a real gateway/shared-store limiter is configured and verified.
- This route inventory is a source review, not a penetration test or independent security certification.


## Costly API abuse controls added

The API middleware now applies separate per-client-IP in-process sliding-window counters to:
- Panchang calculation: `GET /api/panchang/calculate`
- Kundli calculation: `POST /api/kundli/calculate`
- Advanced Jyotish calculation: `POST /api/jyotish/advanced`
- Scripture search: `GET /api/scripture/search`
- Unified knowledge search: `GET /api/search`

Defaults are 10 requests per 60 seconds for calculation routes and 30 per 60 seconds for search routes. Limits and window length are configurable with `COMPUTE_RATE_LIMIT_MAX`, `SEARCH_RATE_LIMIT_MAX`, and `API_RATE_LIMIT_WINDOW_SECONDS`. Rejections return HTTP 429 and `Retry-After`. Regression tests cover search and Kundli throttling, and now also exercise the Panchang and advanced Jyotish calculation routes with a one-request limit, verifying HTTP 429 and `Retry-After` on the subsequent request.

These counters are process-local and can be bypassed across replicas or spoofed if the reverse proxy does not normalize client identity. They are defense-in-depth only; production still requires verified edge/shared-store enforcement, trusted-proxy configuration, and abuse monitoring. Do not set `RATE_LIMIT_SHARED_ENFORCED=true` until that deployment control is actually active.


## Rate-limit configuration validation follow-up — 3 December

The application now validates the newly added expensive-endpoint throttling settings during runtime configuration checks:

- `COMPUTE_RATE_LIMIT_MAX`: 1–10,000 requests per configured window.
- `SEARCH_RATE_LIMIT_MAX`: 1–10,000 requests per configured window.
- `API_RATE_LIMIT_WINDOW_SECONDS`: 1–3,600 seconds.

Regression coverage rejects zero, out-of-range compute/search limits, and invalid window values. This prevents accidental zero/negative or unbounded configuration values from silently weakening the in-process defense. It does not replace the production shared gateway/store requirement.

Commits: `f3745439e73e7d843c76c1954a694fad33f4cde2` (runtime validation), `ad0bb66941e7ea57b52f3a959ede7e58df106ebd` (tests).

**Validation status:** source changes are committed. The exact latest commit still needs a fresh backend test and container-build run; no passing result is claimed here.


## Additional calculation-route regression coverage — 3 December

Added parameterized API tests for both `GET /api/panchang/calculate` and `POST /api/jyotish/advanced`. Each test sets a one-request compute limit, confirms the first approximate calculation succeeds, and confirms the second request from the same test client receives HTTP 429 with a `Retry-After` header. These tests extend route-level coverage; they do not validate astronomical accuracy or production gateway enforcement.

Commit: `4e1366034adaffc986e07fb95321762191a43516`.

**CI status:** the new test commit has not yet been run by GitHub Actions in the available workflow results. Do not treat the tests as passing until the workflow executes.


## Unified-search duplicate-result fix — 3 December

Code review found that mantra entries were emitted once by the general knowledge loop and a second time by the dedicated mantra loop. The general loop now skips entries whose category is `mantra`; the dedicated loop remains responsible for returning them with type `mantra`. A regression assertion now verifies that a matching Gayatri mantra appears exactly once in the unified search results.

Commits: `a9fe3a4a92280e901c1de2feb1eb1f98b0063682` (fix), `912d717cbf221e15de56dd67f88d10957898655f` (test).

**Validation status:** source and regression assertion are committed; CI has not yet run on this head, so runtime success remains unverified.


## Unified-search relevance ranking — 3 December

Improved `GET /api/search` result ordering. Matching entries are now ranked by exact title, title substring, keyword match, then other searchable text. The internal rank is removed before the API response, preserving the public response shape. Added a regression test asserting the exact Hindi title "गायत्री मंत्र" ranks the Gayatri mantra record first and that the internal rank is not exposed.

Commits: `959303ce1ac5869a1a799ae71f3e851953a6a3de` (ranking), `5cfe3e7d18466fb88bd107b1d8e403222c898a83` (test).

**Validation status:** code and regression test are committed; GitHub Actions has not yet reported a run for this head. Ranking behavior remains unverified by executed CI.


## Scripture citation relevance ordering — 3 December

Improved edition-aware scripture retrieval ordering. The resolver still requires every query token to occur in the eligible passage or its citation metadata, and it retains the existing source, edition, rights, artifact-checksum and extraction-confidence gates. Among eligible matches it now ranks an exact phrase in the passage text first, followed by phrase matches in location, work title, keywords, and finally multi-field token matches. The result limit is applied after ranking, so early catalogue entries no longer crowd out stronger later matches. The internal relevance score is removed from returned citations.

Regression coverage adds:
- exact phrase in passage text ranks ahead of a keyword-only match;
- result limit is applied after relevance ordering;
- internal score is not exposed in the response.

Commits: `de0f8ffd055fd7ef24a1b3f02ad1a24d33628898` (resolver), `33cb8beb9397fab5b33aecf67fb69b36afea85fd` (tests).

**Validation status:** code and tests are committed; no CI run has yet been reported for this branch head. This is search relevance improvement, not a claim of textual authenticity or scholarly verification.

## 2026-12-03 — Inline scripture citation guidance

- Updated the AI answer system prompt to require inline citations using only retrieved work title, edition label, and exact location.
- Each citation must be attached to the specific principle it supports; unrelated claims must not borrow a scripture citation.
- Claims not supported by retrieved passages must be presented as practical guidance, not scripture.
- Added regression assertions to the AI prompt test. This is prompt-level guidance; provider behavior and end-to-end citation quality still require runtime tests and manual evaluation.

## 3 December day-end closeout

### Completed in the repository on this date

- Reviewed the FastAPI route inventory and classified public read routes, public pandit-application intake, admin-only routes, acharya-review route, and disabled-by-default Nadi scan intake.
- Hardened Nadi scan intake: shared admin authorization, streamed private writes, declared and streamed byte limits, basic file-signature checks, and cleanup of rejected partial uploads; regression coverage was added.
- Added configurable per-IP throttles for Panchang, Kundli, advanced Jyotish, scripture search and unified search, plus configuration bounds and route-level regression tests.
- Fixed duplicate mantra entries in unified search and added a single-result regression assertion.
- Added unified-search and scripture-citation relevance ordering with regression assertions.
- Added AI prompt safeguards requiring exact inline citations from retrieved work/edition/location metadata and separating practical guidance from unsupported scripture claims; added prompt regression assertions.
- Reviewed the checked-in GitHub Actions workflow. It defines a read-only test job, content/source/corpus validators, API tests and a dependent container/JPL smoke test. Checkout credentials are not persisted in the PR branch workflow.

### Verification status at day end

- Latest PR head inspected: `fa340a2000ddfa48b580dcda6daddc8fb3da1730`.
- Latest head is still PR #94, open and draft; no matching `pull_request` or `push` workflow run was returned, and the commit has no reported status checks.
- The workflow file exists on the PR branch, but its presence does not prove it ran. The base branch workflow configuration also does not expose a manually dispatchable trigger in the reviewed file.
- Consequently, **no claim is made that the Python tests, content validators, Docker build, or JPL smoke test passed on this head**. The connected GitHub interface available in this session can inspect runs but cannot enable repository Actions or dispatch a new run. An owner with repository Actions permissions must confirm Actions are enabled and the PR workflow is allowed to run; then rerun/trigger the workflow and inspect its result.

### Remaining release blockers carried forward

1. Obtain a real CI run for the exact PR head and fix any failures.
2. Implement and verify shared gateway/store rate limiting; the in-process limiter alone is not production enforcement.
3. Review/tighten inline-style CSP and add final CSP regression checks.
4. Verify production CORS origins, HTTPS, secrets, backups, monitoring and proxy body/time limits in the actual hosting environment.
5. Complete external security review and production end-to-end checks before describing the service as production-ready.

This closeout records repository work and the verification boundary; it is not a declaration that all production security or release gates are complete.

## 2026-12-03 evening closeout update

- Reviewed the latest JPL sunrise/sunset and transition-search regression tests against the actual implementation.
- Corrected two stale pytest message matchers: tropical ascendant coordinate validation now matches the function's `latitude|longitude` error text, and invalid transition intervals now match `transition search interval must be positive`.
- Change committed as `d52c69008d9935cb6e312fdeb08d040181a24be7`.
- The commit was fetched back from GitHub and its diff verified.
- GitHub Actions workflow metadata reports the Backend tests workflow as active, but no pull-request workflow run is available for this commit. Test execution is therefore unverified; do not interpret the code commit as a passing test suite.
- The PR branch is 208 commits ahead and 1 commit behind `main`. GitHub currently reports the PR as not mergeable. Both the PR branch and the new main commit modify `index.html`, so a content-level reconciliation may be required; this has not been attempted or assumed resolved.
- The local execution environment does not contain a checkout of this repository, so the full pytest suite could not be run locally in this session.
- Release blockers remain: reconcile the PR with current `main`, obtain a real CI run, review any failing jobs, and confirm the astronomical reference tests with the optional Skyfield/DE440s data available.

## 3 December — final JPL civil-day boundary follow-up

- Added regression tests for the local-civil-day UTC boundary helper:
  - Kanpur/Asia-Kolkata local midnight start and next-midnight end.
  - New York spring-forward 23-hour and fall-back 25-hour civil days.
  - Exact local-midnight offsets on both DST transition dates.
  - Rejection of naive datetimes and tzinfo objects that return no UTC offset.
- Commits: `5cf552e35c45da7be920f71cd020c751b550953c` (India/DST boundary tests), `8cc68a485562a4c67d5db4082184c07de4fbdfe4` (naive-timezone rejection tests).
- Both commits were fetched back from GitHub; the PR head is `8cc68a485562a4c67d5db4082184c07de4fbdfe4`.
- No GitHub Actions run is associated with the latest commit in the available run lookup. The tests are committed but not confirmed executed.
- PR #94 remains open/draft and GitHub reports it as not mergeable. Comparison with `main` reports 211 commits ahead and 1 behind. `index.html` differs between the two branches; no blind overwrite or merge was attempted.
- The current connector does not expose a safe branch-update/rebase operation or workflow-dispatch action. The local session has no checked-out repository, so neither a local pytest run nor conflict-resolution merge can be truthfully reported.

### Remaining blockers after this follow-up

1. Bring the PR branch up to date with `main` and resolve the `index.html` divergence after reviewing both versions.
2. Obtain a real Actions run for the exact head and address any failures.
3. Run the optional Skyfield/DE440s reference tests in the CI/container environment.
4. Complete the production security/deployment gates listed above.

**Day-end status:** JPL civil-day boundary test coverage was extended and committed. Execution, PR reconciliation, CI, and production readiness remain unverified/open.


## Visual Pandit Guide frontend integration follow-up

- Ported the local-only camera/photo preview panel into the PR branch's current index.html + deferred app.js architecture; did not copy the main branch's inline-script implementation.
- Added rear-camera preference, explicit start/stop/capture controls, image-file preview, 10 MB file limit, camera-track cleanup on stop/pagehide, and object-URL cleanup.
- Added tests/test_visual_pandit_frontend.py to check the UI wiring, deferred script integration, camera cleanup, and absence of an image-upload call in this feature.
- Commits: dd921a8ea0a55825b9933154cc3ef95d31e76d88 (app logic), 9651628536c5c36a22867237341ea115cf819a8f (UI panel), 10c9ad36eec6589edc681bd0ed50fe0f6df31da7 (frontend tests).
- Files were fetched back from GitHub and the expected feature/test markers were verified. Tests have NOT been executed; no CI run is associated with the current head.
- This is camera/photo preview only. AI vision inference, room/puja-item recognition, and image-based ritual guidance are not implemented.
- PR #94 remains open/draft and not mergeable; base synchronization and full CI remain release blockers.


## PR base synchronization follow-up

- GitHub showed one new commit on main (`5b7175c24637b41ad2b19222c55d1125ff1629c7`) adding the Visual Pandit Guide camera/photo preview in index.html with inline JavaScript.
- The PR branch already contained the same user-facing panel, but its implementation was moved into the existing deferred app.js architecture with explicit local-only preview and cleanup; the equivalent panel was retained and hardened rather than copying the inline script.
- Created merge commit `6791aaf3856ffa434828e2ce504a7bdf3effc2c6` with the current PR head as first parent and the main commit as second parent, preserving the PR branch tree. Updated the branch using an expected-head check (non-force update).
- Verified compare result is now `ahead` by 217 and `behind` by 0; PR API reports `mergeable=true`, while `mergeable_state=unstable`. PR remains Draft/open.
- GitHub Actions workflow is active and listens to pull_request events targeting main, but no workflow run or status check is currently associated with the synchronized head. Test execution remains unverified; do not merge or mark ready until checks run and pass.

## 2026-12-03 — Scripture resolver hardening and CI closeout

- Hardened `backend/scripture_citations.py` to fail closed when the registry or manifest collections are malformed, and to ignore records whose identifiers are not strings (including unhashable JSON values).
- Added regression coverage for malformed registry collections, malformed passage collections and malformed record identifiers.
- Commits: `996d8345a56139eb2153c0bab3eb45161f332ae9` and `38aa6f223009ef77397e840fbb3042e2efe0e3a2`.
- GitHub Actions run `47159934934` completed successfully. Test job: **443 passed, 2 skipped, 1 warning**. Frontend syntax, religious-content catalogue metadata, scripture source registry metadata, artifact references/checksums and local corpus relationships/checksums passed.
- Production container image build passed, and the container smoke test successfully exercised the bundled JPL engine through the Family Pandit Ji API.
- The two skipped tests are optional astronomy-reference checks; they must not be described as executed or passed. This CI run does not establish independent full-chart accuracy, scripture textual authenticity, rights clearance, mobile sensor behavior or production deployment readiness.
- Remaining warning: Starlette deprecates the current `httpx` TestClient integration and recommends `httpx2`; track dependency compatibility before the release candidate.


## 2026-12-03 — JPL reference checks enabled and CI verified

- Updated the GitHub Actions test job to install the pinned optional Skyfield dependency and download the official JPL DE440s kernel, so the two optional astronomy reference tests run in CI instead of being skipped.
- CI exposed transcription errors in the manually entered Lahiri reference fixture. Corrected the Sun, Mercury and Venus sign/degree entries against the JPL output and the fixture's sign-degree-minute arithmetic; no astronomy calculation code was altered to hide the discrepancies.
- Regression/fixture commits: `f1e20e29f1114e48d9a34ee4a0393adf5faf8a48`, `04b6bb1ec738bb512c2b3b25bb096ef7f5e7df41`, and `f9e6dc068e422ef6cb5025632bf44a73365a9198`; workflow setup commit: `b051fd358436f1c99f45a59fe183d38ba2c898cb`.
- Latest GitHub Actions run **#489 / 47164310244** completed successfully: **445 passed, 0 skipped, 1 warning**. Both optional JPL reference tests ran. Frontend syntax and content/scripture metadata/checksum validations passed.
- Production container image build passed. Container smoke test successfully exercised the bundled JPL engine through the Family Pandit Ji API.
- Remaining warning: Starlette deprecates the current `httpx` TestClient integration and recommends `httpx2`; track dependency compatibility before RC.
- PR #94 is still open and Draft, but GitHub currently reports `mergeable=true`. It has not been merged. Passing CI is not a production deployment or mobile-device sign-off.
- These tests validate selected reference positions and ascendant calculation, not full-chart accuracy across dates/locations, all Panchang conventions, scripture textual authenticity, rights clearance, mobile sensors, or production deployment readiness.


## 3 December — AI Answer Engine regression and CI #500 closeout

- Added provider URL validation regressions for malformed ports and IPv6 authority values, alongside the existing timeout and URL safety checks.
- Added multilingual fallback regression coverage for Hindi, Sanskrit and English, and explicit rejection of unsupported language identifiers with HTTP 422.
- Added a prompt-level integration assertion that the AI provider receives retrieved scripture provenance (work, edition and exact passage location) when a scripture passage is resolved.
- Commits: `b565daf` (provider URL validation), `f979787` (URL/multilingual regressions), and `6adf0196594a72adccb44fa2310eb4eef68d37ac` (citation-context and language validation tests).
- GitHub Actions run #500 / 47167001265 completed successfully. The API/test job passed; the production container image build passed; the container smoke test successfully exercised the bundled JPL engine through the Family Pandit Ji API.
- This confirms the tested code paths and container startup/smoke path only. It does not certify provider answer quality, full multilingual translation quality, complete scripture corpus coverage, complete Jyotish accuracy, mobile behavior or production deployment configuration.
- PR #94 remains open and Draft. No merge or deployment was performed.


## Latest PR-head CI verification — 3 December 2026

- The audit document was last updated before the latest documentation commit had a matching workflow result.
- GitHub Actions run **47168106584** for PR #94 completed with both jobs successful: `test` and `container-build`.
- This run is the latest result returned by the commit-scoped `pull_request` lookup for the current PR head `a3a7496a07d20a7eb1d1e0fbc578dc3d5b9d3a99`.
- The successful test job and container build provide CI evidence for that exact head. They do not establish production configuration, external security review, live shared rate limiting, mobile-device behavior, corpus rights/textual accuracy, or release readiness.
- PR #94 remains open and Draft; no merge or deployment was performed.

## 3 December — external CSS and rate-limit spoofing regression

- Extracted the page's inline `<style>` block and 23 repeated inline-style patterns into the same-origin `/app.css` asset; `index.html` now has no inline `style` element or `style=` attributes.
- Added a same-origin CSS route, included the stylesheet in the PWA app-shell cache, and bumped the shell cache to v6.
- Tightened stylesheet-element CSP to `style-src 'self'` and `style-src-elem 'self'`. The app still uses JavaScript-driven element style attributes for live UI states, so `style-src-attr 'unsafe-inline'` remains explicitly scoped to attributes rather than style elements; this is a partial hardening, not a claim that all inline styling is eliminated at runtime.
- Added frontend/API assertions for external CSS delivery, CSP directives, and the v6 app-shell cache.
- Added a regression proving changing the client-supplied `X-Forwarded-For` header does not bypass the per-process /api/ask rate limit. The app keys its local guard to the ASGI peer address and does not trust an unconfigured client header.
- Commits: `15b158c` (externalize page styles), `b520fea` (new CSS asset), `e9ac31f` (CSS route and CSP), `98f46a5` (PWA cache), `1382a2b` (frontend tests), `dc76feb` and `08bf05b` (API tests), `40c5bbad998d4839f807b245e84b7326b2eff6cc` (forwarded-header spoofing regression).
- CI run `47170390654` on the preceding head completed the `test` job successfully; its `container-build` job was still in progress at the time of this entry. The later spoofing regression commit requires its own CI run.
- Production still requires a genuinely shared gateway/store rate limit; the in-process counters are defense-in-depth only and are not multi-worker or multi-replica enforcement. No production gateway/store has been provisioned or verified.

- Follow-up CSS compatibility fix: removed 72 generated `!important` flags so existing JavaScript `element.style` visibility/layout updates continue to override the extracted stylesheet as they did before. Added a regression assertion that the shared stylesheet contains no `!important` declarations.
