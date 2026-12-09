# Kundali Engine Test Report

**Branch:** `kundali-engine-validation-2026-12-09`  
**PR:** [#131](https://github.com/parmodtiwari82-bit/Familypanditji/pull/131) — open, not merged  
**Verified commit:** `96211035a1074f7376fdc032219ce22fc90ae220`  
**GitHub Actions run:** [48222999602](https://github.com/parmodtiwari82-bit/Familypanditji/actions/runs/48222999602)

## Automated results

- **344 tests passed**
- **0 test failures**
- **1 warning:** Starlette/httpx deprecation notice
- Frontend JavaScript syntax validation: passed
- Scripture/content and provenance validators: passed
- Container build: passed

Coverage added or updated includes:
- UTC/Julian Date and timezone-aware parsing, including DST gaps/folds
- DST-safe elapsed-time Panchang transition search
- All 16 Shodashvarga chart outputs and selected segment boundaries
- Dasha parent/child continuity, birth-period selection and UTC elapsed durations
- Sunrise-anchored daily Panchang and no-sunrise fallback
- Graha Gochar and bounded transit date ranges
- API response contracts, error handling, fallback behavior and data-retention labels

## Not yet independently certified

The repository and CI workspace do not contain the DE440s binary kernel. Therefore the actual Skyfield+DE440s numerical path has not been compared in this run against an independent ephemeris using identical time, location, ayanamsa and house conventions. JPL API wiring is covered with deterministic injected fixtures, but that is not a substitute for a real-kernel comparison.

The current implementation still labels these limits:
- Linear Lahiri-like approximation, not authoritative Lahiri/Chitrapaksha
- Mean Rahu/Ketu, not true nodes
- IAU 2006 mean obliquity without nutation
- Whole-sign houses
- Standard unobstructed horizon sunrise/sunset
- Retrograde status unavailable until planetary velocity is supplied

**Conclusion:** coding and automated CI/container checks are complete and green. Do not describe the engine as 100% bug-free, numerically certified or launch-certified until real-kernel and independent tradition/reference comparisons are completed.
