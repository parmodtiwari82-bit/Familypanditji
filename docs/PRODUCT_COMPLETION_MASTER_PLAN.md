# Family Pandit Ji — Product Completion Master Plan

**Owner:** Product owner (user)  
**Working branch:** `product-completion/master-plan-20261209`  
**Baseline:** `kundali-engine-validation-2026-12-09` (PR #131)  
**Product goal:** A Hindi/Sanskrit/English Sanatan digital ecosystem with an in-app knowledge base, calculation engines, guided puja, voice interaction, Vastu guidance and (later) verified Pandit/commerce workflows.

This document is the source-of-truth backlog for completing the existing product. It does not declare the product launch-ready. Every capability must be classified as implemented, partial, missing or blocked, and must have acceptance evidence before it is marked complete.

## 1. Non-negotiable engineering rules

1. Do not overwrite or discard the owner's local uncommitted work. Work on isolated Git branches and preserve all existing changes.
2. Do not merge a feature branch into `main` without checking its exact diff, CI status and dependency/base-branch relationship.
3. No feature is complete because code exists. Completion requires automated tests, relevant API/UI smoke tests and evidence on the exact commit.
4. Never describe an approximation, draft scripture, unreviewed religious procedure or AI-generated claim as authoritative or verified.
5. Prefer free/open-licensed source texts and libraries. Record source edition, rights, provenance, checksum and acquisition method. Do not ingest copyrighted material without documented permission.
6. Keep user birth details private. Calculation endpoints must not persist them unless a separately approved, consent-based account feature is designed.
7. Keep secrets out of source control, browser bundles, chat and logs.
8. No fake Pandit profiles, fake reviews, simulated payments or fabricated test evidence.
9. Build the core app first. Do not add unrelated features while a release-blocking module remains incomplete.
10. The target of 1 January 2027 is a planning target, not a promise that public production release is safe. Use a restricted demo if mandatory release gates are not satisfied.

## 2. Existing baseline — verified from repository documentation and CI

### Kundali Engine v1
- PR #131 contains the four-part engine implementation: astronomy adapter, D1 and 16 configured Shodashvargas, Vimshottari, Panchang/Gochar and API/UI integration.
- GitHub Actions for PR #131 completed successfully on commit `2e72caf776e28d76d59d962afdf7ddb8e91db165`: backend test job and production-container build/API smoke job succeeded.
- The test report records 347 passing tests, frontend JavaScript syntax validation, scripture/content/provenance checks, a production Docker build, a real bundled-DE440s API smoke test and 9/9 JPL Horizons tropical-longitude comparisons.
- These results validate the implemented software paths, not every Jyotish tradition or prediction.
- Remaining declared limits: approximate linear Lahiri ayanamsa; mean Rahu/Ketu; GAST/GMST ascendant with IAU 2006 mean obliquity; whole-sign houses; no retrograde velocity output; regional Panchang observance, Dasha year convention and varga/dignity/friendship rules still need tradition-specific validation.
- Keep PR #131 as the current Kundali engineering baseline. PR #133 is a separate narrow regression/provenance branch; do not treat it as the complete engine or merge it blindly.

### Current app foundations
- Responsive browser app/PWA, Hindi/Sanskrit/English selection, chat interface, device-dependent browser speech, Sadhana tracker and FastAPI backend exist.
- Catalogue APIs exist for starter knowledge, mantras, puja guides, puja samagri, samskaras, Panchang, temples and Pandit applications.
- Scripture search currently has 701 Sanskrit Bhagavad Gita records from a pinned public-domain dataset. It is not a complete Veda/Purana/Upanishad corpus, and records have not all been cross-checked against a critical edition.
- Starter mantras, knowledge, puja guides and samskara content are drafts requiring traceable sources and qualified review.
- Satyanarayan Katha is a simplified Hindi listening demo, not a verified word-for-word canonical edition; browser playback is device-dependent and is not guaranteed to continue in the background.
- Pandit application intake and a private review queue exist; there is no full availability, booking, messaging or payment lifecycle.
- No production hosting/domain, payment gateway, production voice provider, legal approval or operational sign-off is configured in the repository.

## 3. Required product workstreams and acceptance criteria

### A. Core app experience — PARTIAL
- Complete responsive navigation and consistent module entry points.
- Add robust loading, empty, offline, API-error and permission-denied states.
- Test Android Chrome and supported desktop browsers at mobile/desktop widths.
- Verify language switching across all screens; do not show untranslated placeholder content as complete.
- PWA install/update behavior must be tested on real devices.

**Acceptance:** documented user journeys pass on supported Android and desktop browsers; no broken navigation or silent failures.

### B. AI Pandit Ji conversation engine — PARTIAL
- Keep retrieval-first behavior: search the in-app reviewed corpus before asking the model to compose.
- Return source citations and an explicit grounding state. If no supporting source is found, disclose that; do not fabricate a scriptural citation.
- Separate scripture-grounded answers, general cultural explanations and personal/astrological interpretation.
- Add prompt-injection, unsupported-claim, hallucination and language-quality regression tests.
- Support Hindi, Sanskrit and English; romanized Hindi support must be separately tested rather than assumed.
- Ollama is a local development option, not the production voice/AI hosting plan. Production provider, privacy terms, usage limits and cost budget remain owner decisions.

**Acceptance:** fixed evaluation set in all three languages; citation integrity and refusal/uncertainty behavior pass; provider outage falls back safely.

### C. Scripture and dharmic knowledge repository — PARTIAL / MAJOR GAP
- Build a versioned, in-app corpus for the agreed texts: Vedas, principal Upanishads, Bhagavad Gita, Puranas including the 18 Mahapuranas, and selected supporting dharmic literature.
- Use only public-domain or appropriately licensed editions; preserve edition and textual variants rather than silently merging them.
- Add a reproducible ingestion pipeline with rights checks, checksums, source metadata, language/script metadata, section/verse segmentation and quality reports.
- Build retrieval/ranking that supports Devanagari Hindi/Sanskrit and English translations where rights permit; distinguish lexical search from semantic retrieval.
- Require citations down to text/section/verse and show edition/translation context.
- Keep unreviewed content visibly draft; do not claim the corpus is complete until coverage is measured.

**Acceptance:** coverage manifest by text/edition; rights evidence; ingestion reproducible from pinned source artifacts; retrieval tests for known passages and negative/no-match cases.

### D. Puja, mantra, aarti, katha and samskara modules — PARTIAL / MAJOR GAP
- Expand beyond the Satyanarayan demo to the agreed puja catalogue: daily puja, Rudrabhishek, Havan, Ganesh/Lakshmi/Satyanarayan and other requested pujas, Akhand Ramayan and Bhagwat listening/reading pathways, all aartis and kathas in the approved scope.
- Each procedure must identify sampradaya/region/variation, source edition, required materials, sequence, mantra text and pronunciation guidance.
- Add samagri quantities/checklists and safe substitutions only when supported by the cited tradition.
- Separate canonical text from simplified narration or explanatory adaptation.
- Audio must have explicit user-start controls and clear device/background limitations until a supported native audio service exists.

**Acceptance:** each published item has traceable source and rights status, editorial review record, structured steps, test coverage and clear variation labels.

### E. Panchang and muhurta — PARTIAL
- Kundali PR #131 includes Panchang limbs, sunrise/sunset and transition fields, but approximate ayanamsa and regional observance limitations remain.
- Define the supported regional convention and calendar rules before presenting ritual observance as authoritative.
- Add reproducible golden vectors for multiple Indian locations, dates, timezone boundaries and sunrise/no-sunrise cases.
- A muhurta engine is not currently claimed; implement only after rules and reference cases are defined.

**Acceptance:** documented regional convention, validated golden vectors and transparent uncertainty/fallback labels.

### F. Vastu guidance — MISSING / NOT VERIFIED
- Implement room/door/temple/kitchen/toilet/bathroom direction guidance, house-plan review and new-house planning.
- Camera walkthrough must request permission, explain what is captured, avoid uploading by default and show the user how to correct detected directions.
- Compass/direction must use a documented sensor/geolocation strategy; do not claim an in-app compass can replace unavailable device sensors or calibration.
- Advice must show the rule/source and distinguish tradition-specific guidance from structural/safety advice.

**Acceptance:** device tests for sensor permission/calibration, known-direction test fixtures, privacy review and clear limitations.

### G. Voice and morning spiritual alarm — PARTIAL / MISSING
- Current browser speech is device-dependent; it is not a dedicated spiritual voice service.
- Design the subscribed morning mode with user-selected time, timezone, days, volume, content rotation and custom mantra list.
- Respect Android/iOS background execution and notification/alarm restrictions; do not promise reliable locked-screen playback from a browser PWA.
- Obtain voice/audio rights and budget approval before selecting a hosted voice provider.
- Provide text fallback and user controls to pause/disable.

**Acceptance:** supported-device matrix, scheduled-notification tests, audio start/stop tests, consent and accessibility checks.

### H. Pandit directory, verification and booking — FOUNDATION ONLY
- Current private application and review queue are not a booking marketplace.
- Add consent-based profile onboarding, evidence review, qualification/tradition metadata, admin audit trail, availability, service areas, booking, cancellation, rescheduling, messaging and dispute handling.
- Only real verified profiles may appear publicly. Verification scope must be accurately described; do not imply government certification.
- Add secure document handling only after retention/deletion and access controls are designed.

**Acceptance:** end-to-end test with test profiles, verified-only visibility, booking lifecycle and support/dispute process.

### I. Puja samagri commerce, payments and subscriptions — MISSING
- Define product catalogue, stock, pricing, shipping, tax/invoice, cancellation, refund and support policies.
- Select gateway only after owner account and merchant requirements are known.
- Verify signed webhooks, idempotency, reconciliation, refunds and failed-payment behavior.
- Subscription entitlements must be enforced server-side; do not rely on client-only flags.

**Acceptance:** sandbox and controlled live transaction tests, refund/reconciliation evidence, terms and customer support.

### J. Admin, security, privacy and operations — PARTIAL / MAJOR GAP
- Build authenticated role-based admin console for content, source provenance, Acharya reviews, Pandit verification, moderation, user support and audit logs.
- Add persistent database/migrations, backups, restore drills and retention/deletion jobs.
- Perform security review for authentication/authorization, injection, CSRF where applicable, dependency vulnerabilities, rate limiting behind proxies, logging and secret handling.
- Replace preliminary privacy/terms notices with operator/provider-specific legal review and monitored contact/grievance channels.
- Add monitoring, alerting, incident response and rollback.

**Acceptance:** role/permission tests, security checklist, restore evidence, legal approval and operational runbook.

### K. Mobile distribution and release — NOT COMPLETE
- Decide whether the first release is a responsive PWA, Android package, iOS package or staged combination.
- Verify native capabilities required for background audio, alarms, camera and sensors; a PWA alone may not satisfy all requirements.
- Create signed builds only after package identity, signing-key custody, privacy declarations and store requirements are settled.
- Deploy staging, run smoke tests, then obtain explicit product-owner go/no-go.

**Acceptance:** installable tested build(s), staging URL, release commit, rollback plan and signed go-live record.

## 4. Delivery order

1. Preserve and reconcile Kundali PR #131 with the owner's local working tree; keep its known accuracy limits visible.
2. Complete core app/API reliability and establish a full end-to-end regression baseline.
3. Implement the scripture source/rights/ingestion and retrieval foundation before expanding AI claims.
4. Expand puja/mantra/aarti/katha content using the same provenance and editorial workflow.
5. Complete Vastu and voice/alarm only after device capability and privacy constraints are tested.
6. Implement admin/security/operations foundations.
7. Implement Pandit booking and commerce only after their real-world policies and owner accounts exist.
8. Complete mobile distribution, staging and release gates.

Work in small, reviewable pull requests. Each workstream must have a status, owner decision if blocked, test command, CI link and acceptance evidence.

## 5. Release decision

A green CI run is necessary but not sufficient for public launch. If corpus rights/review, regional Panchang validation, security/privacy, legal notices, provider configuration, operational support or any advertised booking/payment/voice capability is not ready, do not enable or advertise that capability. A restricted private beta/demo may be released with clear disclosures; it must not be represented as the full production ecosystem.
