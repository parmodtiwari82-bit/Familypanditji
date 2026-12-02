# Dual-platform release plan

## Release target

- Product release-candidate readiness target: 2026-12-25.
- Owner procurement and production setup window: 2026-12-26 through 2026-12-29.
- Final end-to-end testing and go/no-go: 2026-12-31.
- Public launch target: 2027-01-01, subject to the release gates below.
- Supported launch surfaces: Android and iOS, with a responsive web/PWA fallback for both platforms.

These are project targets, not a guarantee of app-store approval or of third-party account provisioning by a fixed date.

## Current verified repository state

- The application currently has a responsive web entry point at `index.html`, a web app manifest and a service worker.
- The repository root does not currently contain native `android/` or `ios/` application projects.
- Therefore the current product is a web/PWA beta, not yet a signed Android or iOS store application.

## Delivery approach

The 25 December target is for a tested product release candidate and a clear owner handoff—not a claim that external hosting, store accounts, signing credentials or third-party approvals are already available. Prioritize the shared PWA and backend journeys first; native store artifacts must pass their own build and device gates.

1. Keep one shared product and backend; do not fork product logic by platform.
2. Complete and test the responsive PWA so users can install it from supported Android and iOS browsers as an interim route.
3. Assess and implement a maintainable native packaging layer (for example, Capacitor) only after the frontend/API origin, offline behavior, permissions, deep links, audio playback and secure storage are verified. A thin remote-website wrapper is not an acceptable substitute for a tested mobile experience.
4. Build and test Android release artifacts (APK for owner testing, AAB for Play distribution) on a reproducible CI/build environment.
5. Build and test the iOS archive/IPA using macOS and Xcode, with signing configured for the owner's Apple Developer account. The owner or an authorized Mac/CI runner must provide the signing and store credentials; never commit certificates or secrets.
6. Test real devices, accessibility, language/script rendering, voice input/output, audio interruption/background behavior, network loss/recovery, privacy disclosures and store compliance.

## External dependencies and owner actions

- Google Play Console developer account and required identity/organization verification.
- Apple Developer Program membership, App Store Connect access and signing setup.
- A macOS/Xcode build runner for iOS signing and archive validation.
- Final production domain, HTTPS hosting, privacy/contact details, store screenshots and listing copy.
- Store review and approval are controlled by Google and Apple; the project cannot guarantee approval by 2027-01-01.

## Release gates

Do not label either store build launch-ready until its signed artifact installs on real devices and passes the platform smoke tests. Do not claim that a PWA install is the same as a Play Store or App Store listing. If store approval is still pending on 2027-01-01, launch the tested PWA/web experience and publish the native store apps when approved.
