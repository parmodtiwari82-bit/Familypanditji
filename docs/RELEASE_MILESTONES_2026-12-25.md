# Family Pandit Ji — Release Milestones

## Agreed target dates

- **2026-12-25 — Product-completion candidate:** finish the planned application scope, stabilize the backend/frontend, prepare Android and iOS release candidates, complete automated tests, and hand over the purchase/setup checklist. This is a target, not permission to waive quality or security gates.
- **2026-12-26 to 2026-12-29 — Owner procurement and setup:** domain, hosting, required developer/store accounts, production configuration, privacy/contact details, and any approved paid services. Prefer free/open-source options where viable.
- **2026-12-31 — Final test and go/no-go:** run the full regression suite, production-like staging smoke tests, security/privacy checks, real-device Android/iOS tests, backup/rollback checks and owner acceptance. Block launch on any critical failure.
- **2027-01-01 — Public launch target:** release the approved web/PWA experience and native store apps only where their signed builds have passed testing and the relevant store has approved them.

## Definition of product-completion candidate (25 Dec)

1. Core user journeys work end-to-end; no placeholder is described as complete.
2. Local-first scripture/knowledge content has source, edition, rights and review status; unverified items remain visibly unverified and are excluded from authoritative answers.
3. Puja/katha/mantra sessions have clear preparation, materials, step-by-step flow, safety notes, voice controls and honest audio disclosures.
4. All 22 Eighth Schedule languages plus English are represented in the language architecture; actual UI, content, search and speech support are explicitly capability-rated. No language is advertised as fully supported until tested.
5. Kundli/Panchang limitations and accuracy are disclosed; golden test vectors and review gates are passed before consequential claims.
6. Android and iOS have reproducible release candidates; if native builds cannot pass, the tested responsive PWA is the fallback, not a false claim of store readiness.
7. Automated tests, staging smoke tests, privacy/security checks, accessibility checks and release notes are prepared.

## Store and external dependency caveat

Google Play and Apple App Store account verification, signing credentials, review queues and approval decisions are controlled by the owner and the platforms. They cannot be guaranteed by the engineering deadline. Owner credentials/certificates must never be committed to the repository. If store approval is pending on Jan 1, launch the tested PWA/web version and publish native apps once approved.

## Release rule

Dates do not override safety, religious-source rights, privacy, security or platform quality gates. Record every incomplete item and its impact; do not mark the release launch-ready if a critical gate fails.
