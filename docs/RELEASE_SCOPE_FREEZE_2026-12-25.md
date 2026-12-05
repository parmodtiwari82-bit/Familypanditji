# Release scope freeze — 25 December 2026

**Scope freeze effective: 3 December 2026. Target: feature-complete release candidate by 25 December 2026.**

No new product features are to be added before the release candidate unless the repository owner explicitly overrides this freeze. Work is limited to implementing and completing the already agreed scope, bug fixes, security/privacy work, accessibility, tests, documentation, and release blockers.

## Included final scope

- Core Family Pandit Ji Q&A and scripture-grounded knowledge experience.
- Scripture corpus integrity, provenance, rights and citation eligibility controls; only rights-cleared sources may be enabled.
- Puja, mantra, samskara, vrata/katha and guided ritual flows, with accurate status labels and source/review limitations.
- Kundli and Panchang modules with precision limitations disclosed; no unsupported claims of validated calculations.
- Pandit directory foundation and its explicitly documented booking/KYC limitations unless full verification and payment dependencies are completed.
- Existing Nadi Vidya research standby and private consent-gated scan intake; not public readings or unrestricted manuscript ingestion.
- Proposed subscription catalogue and Morning Alarm specification; billing and native alarm playback remain unavailable until fully implemented and tested.
- AI Vastu inspection, in-app compass with sensor/manual fallback, camera walkthrough, and direction-aware new-house conceptual room zoning, as specified in `docs/AI_VASTU_INSPECTION.md`.
- Existing responsive web/PWA, voice and admin/review foundations, within their documented limitations.

## Out of scope until after release

- Any newly proposed product module or enhancement not listed above.
- Expanding language/voice scope beyond the already agreed Hindi, Sanskrit and English.
- New marketplace, commerce, payment, subscription or alarm capabilities beyond what can be safely completed and tested within this release.
- Unverified bulk scripture/manuscript imports or copyrighted material without clear reuse rights.

## Release gates

1. Implement the listed features; do not treat specifications or placeholder UI as complete functionality.
2. Run and record automated tests on the exact release candidate commit.
3. Verify production container/build and deployment configuration.
4. Complete privacy, security, permissions, data-retention and deletion checks, especially camera, location, home-layout and personal data.
5. Verify compass sensor/manual fallback on supported and unsupported devices; verify camera permission denial and shutdown behavior.
6. Validate Vastu outputs as source-cited traditional guidance, with uncertainty and non-destructive/safety-first advice.
7. Verify scripture rights/provenance and calculation accuracy limitations; obtain qualified review where required.
8. Complete staging smoke tests, backup/restore, monitoring, rollback and owner acceptance.

## Date commitments

- **25 Dec 2026:** target feature-complete release candidate and documented blocker list.
- **31 Dec 2026:** final end-to-end testing and owner sign-off.
- **1 Jan 2027:** launch only if all production gates and external dependencies are satisfied.

Dates are targets, not a reason to bypass safety, legal, quality or external-account requirements. A release must be marked blocked rather than falsely declared complete when a gate fails.
