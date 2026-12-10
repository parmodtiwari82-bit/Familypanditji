# Kundali Engine — Four-Part Coding Completion Plan

**Branch:** `kundali-engine-validation-2026-12-09`  
**Rule:** Complete the implementation of each part before starting the next. Do not stop a part after partial implementation. Full functional/regression testing begins only after all four coding parts are complete. GitHub Actions may still run its automatic checks on commits; those are not a substitute for the planned final test phase.

## Part 1 — Astronomical calculation foundation
**Coding status: COMPLETE — final functional testing is deliberately deferred until Parts 1–4 are coded.**
- [x] Birth timestamp parsing, IANA timezone validation, DST/ambiguous-time handling and coordinate validation.
- [x] Consistent UTC conversion and calendar-based Julian Date calculation.
- [x] Tropical planetary positions through local DE440s/Skyfield; one shared J2000 mean-node implementation with explicit mean-node-only convention.
- [x] Named Lahiri-like approximation interface with machine-readable epoch, rate and limitations metadata.
- [x] Ascendant foundation using Skyfield GAST or approximate GMST, with IAU 2006 mean obliquity; WGS84 coordinates and whole-sign house metadata.
- [x] Sunrise/sunset paths, including local civil-day boundaries in the JPL path and explicit horizon limitations.
- [x] DE440s UTC date-range checks, required-kernel-target validation, no implicit downloads, dependency errors and safe API failure responses.
- [x] Astronomy provenance surfaced in Kundali, Panchang and engine-status responses.

**Known accuracy limits carried into the final test phase:** Lahiri remains a linear approximation; Rahu/Ketu are mean nodes (not true nodes); IAU 2006 mean obliquity excludes nutation; houses are whole-sign; sunrise/sunset uses a standard unobstructed horizon in the JPL path. Part 1 coding completion does not mean astronomical validation or launch certification.

## Part 2 — Birth chart and divisional charts
**Coding status: COMPLETE — final functional and traditional-convention validation is deferred until Parts 1–4 are coded.**
- [x] D1/Rashi chart includes seven classical planets, mean nodes when supplied, Lagna, sign, degree within sign, nakshatra/pada, house placement and house-system metadata.
- [x] Shodashvarga output includes D1, D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D27, D30, D40, D45 and D60.
- [x] Uniform varga segment mapping and exact-boundary policy; D30 uses unequal Parashari segment widths.
- [x] Consistent shared D9/Navamsa mapping; each varga returns transformed sign and degree within that varga sign.
- [x] Invalid divisions, unsupported methods, malformed longitudes and incomplete seven-planet inputs are rejected.
- [x] Sign-level exaltation/debilitation/own-sign data and classical seven-planet natural friendship data are exposed with scope limitations.
- [x] Retrograde status is explicitly marked unavailable rather than guessed because current ephemeris responses do not supply planetary velocities.
- [x] D1, Navamsa and all varga outputs retain Lagna where available.
**Validation still required:** independently compare all varga mappings and boundary cases against the selected Parashari reference convention; sign-level dignity and friendship rules need expert review. Coding completion is not a claim of astrological certification.

## Part 3 — Time-based Jyotish and Panchang
**Coding status: COMPLETE — final formula and convention tests are deferred until all four parts are coded.**
- [x] Vimshottari Mahadasha, Antardasha and Pratyantardasha generation.
- [x] Birth balance and inclusive-start/exclusive-end periods; nested final boundaries are clamped to exact parent end instants.
- [x] Dasha durations use elapsed UTC time, avoiding DST wall-clock drift.
- [x] Explicit 365.2425-day year convention and machine-readable period metadata.
- [x] Panchang five-limb structured output, including Vara.
- [x] Sunrise-anchored daily Panchang calculation with explicit local-noon fallback where sunrise is unavailable.
- [x] Approximate and DE440s Panchang transition calculation paths with local timezone output.
- [x] Sidereal Graha Gochar calculations and bounded date-range snapshots, optionally referenced to natal Lagna/Moon whole-sign houses.
- [x] Mean-node convention is consistently applied and exposed; true-node calculations are not claimed.
**Validation still required:** compare Dasha timing conventions with the chosen Jyotish standard; compare Panchang boundaries and sunrise-based observance against regional references; validate transit longitudes and transition times independently.

## Part 4 — API integration and complete engine output
**Coding status: COMPLETE — formal testing starts only after this coding completion checkpoint.**
- [x] Unified `POST /api/kundli/calculate` and `POST /api/jyotish/advanced` responses with D1, all Shodashvargas, Dasha, birth Panchang, Lagna/houses and provenance.
- [x] Daily Panchang API defaults to local sunrise; explicit `time` requests remain instant-based; polar no-sunrise fallback is labeled.
- [x] Added `POST /api/jyotish/transits` with validated date range, interval, optional natal Lagna/Moon references and snapshot limits.
- [x] Request validation, 422 input errors, 503 calculation errors, JPL prerequisites, kernel target validation and transparent auto fallback are wired.
- [x] Added Kundali, Panchang and transit API documentation and JSON schemas.
- [x] Updated in-app forms and result rendering for all 16 vargas, Dasha, Panchang sunrise behavior and Gochar snapshots.
- [x] Birth-chart and transit endpoints report that submitted birth details are not stored by these endpoints.
- [x] All planned coding and documentation parts are now complete; final tests and independent comparisons may begin.

## Final testing phase (after Parts 1–4 coding)
- [x] Formula-boundary, invalid-input, Shodashvarga and Dasha invariant tests.
- [x] Real local DE440s kernel downloaded during the production Docker build and exercised through the actual Kundali API; the binary is not committed to Git and no request-time download occurs.
- [x] Independent NASA/JPL Horizons quantity-31 comparison of geocentric apparent tropical longitudes: 9 of 9 comparisons passed at two UTC epochs; maximum observed difference 0.050 arcsecond against a 30 arcsecond tolerance. This validates the tropical longitude path, not sidereal/Jyotish conventions.
- [x] Regression tests for timezone gaps/folds, UTC rollovers, DST-safe elapsed-time Dasha and Panchang transitions.
- [x] API integration, error-path, auto-fallback, sunrise Panchang, Gochar and response-schema tests.
- [x] Production API smoke test confirms 9 planetary placements, all 16 configured Shodashvarga outputs, Vimshottari data, Lagna, birth Panchang and data-retention contract.
- [x] Full GitHub Actions test and production container-build workflow passed.

**Latest verified CI:** workflow run `48227527993`, branch head `76c04d91cdf4a805ee0919d57c99952aeb0c9d33`; **347 passed, 1 non-blocking deprecation warning**. Frontend syntax, content/provenance validation, Docker build, real DE440s API smoke and 9 Horizons comparisons all passed.

**Remaining release/certification limits:** Lahiri remains approximate; nodes are mean, not true; ascendant uses GAST/GMST with IAU 2006 mean obliquity; houses are whole-sign; regional Panchang observance, Dasha convention, and all divisional-chart/dignity/friendship rules still need independent tradition-specific review. The API correctly reports `certified_vedic_engine: false`. The current v1 coding and engineering validation are complete, but the engine must not be marketed as a certified or universally complete Jyotish authority.
