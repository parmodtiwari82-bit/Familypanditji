# Family Pandit Ji Website Plan

## Decision

The website is part of the same Family Pandit Ji product, not a separate project. It will use the same frontend, backend APIs, local-first religious knowledge store, content provenance and release gates as the Android/iOS clients.

## Current verified state

- The repository already has a responsive browser application in the root `index.html`.
- It has a web app manifest and service worker and is installable as a Progressive Web App in supported browsers.
- It is not yet a deployed public website: no production domain/hosting has been configured in this repository.
- The current homepage and language selector are still primarily Hindi/Sanskrit/English; the all-India language target is not yet fully implemented.
- The current web app and APIs still have beta limitations documented in `README.md` and `LAUNCH_HANDOFF.md`.

## Website scope for the 25 December 2026 completion target

1. Public responsive home page with clear product identity and honest beta/feature status.
2. Core digital Pandit Ji question-answer experience.
3. Search across locally packaged scripture passages and reviewed knowledge, with source/edition/rights citations; do not depend on general web search at answer time.
4. Guided puja, katha, mantra, aarti, vrata and samskara flows with material checklists, step-by-step controls and safety disclosures.
5. Kundli and Panchang interfaces with precision/validation limitations visible.
6. Language and script selection built around all 22 Eighth Schedule languages plus English, with explicit per-feature text/voice readiness; do not silently label untranslated content as supported.
7. Accessibility, mobile responsive layouts, privacy/terms/contact information and SEO/share metadata.
8. Shared API and content backend for web, Android and iOS.

## Website and app relationship

- Website: accessible through a browser on desktop and mobile.
- PWA: installable website experience on supported Android/iOS browsers; it is not the same as a native store app.
- Android: separately packaged and device-tested app release.
- iOS: separately packaged, signed and device-tested app release requiring macOS/Xcode and Apple signing.
- All clients should call the same secured backend and use the same versioned content contracts.

## Procurement window and launch

- 25 December: website/app release-candidate handoff target.
- 26–29 December: owner purchases/configures domain and hosting, store accounts and approved external services.
- 31 December: final staging and real-device tests; go/no-go.
- 1 January 2027: public website/PWA launch target. Native store availability depends on signed build readiness and store approval.

## Launch gates

Do not call the website production-ready until the domain has HTTPS, production hosting and environment secrets are configured, backups/monitoring/rate limits are enabled, privacy/contact details are published, and staging smoke/security/accessibility checks pass. Do not claim a feature or language is complete unless it has been implemented and tested.
