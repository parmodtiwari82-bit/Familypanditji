# Kundali Engine — Final Automated and Astronomy Validation Report

**Implementation branch:** `kundali-engine-validation-2026-12-09`  
**Pull request:** [#131](https://github.com/parmodtiwari82-bit/Familypanditji/pull/131) — open, not merged  
**Verified commit:** `76c04d91cdf4a805ee0919d57c99952aeb0c9d33`  
**GitHub Actions run:** [48227527993](https://github.com/parmodtiwari82-bit/Familypanditji/actions/runs/48227527993)

## Final CI results

- **347 tests passed; 0 failed**
- One non-blocking Starlette/httpx deprecation warning
- Frontend JavaScript syntax validation: passed
- Scripture/content and provenance validation: passed
- Production Docker image build: passed
- Production-image API smoke test using the bundled local DE440s kernel: passed
- API response confirmed: 9 planetary placements, all 16 Shodashvarga outputs, Vimshottari data, Lagna and birth Panchang (including sunrise/sunset and transition fields)
- Birth-chart endpoint reports `not_stored_by_this_endpoint`

The DE440s binary is not committed to Git. The production Docker build downloads it explicitly, bundles it into the image, and the CI container exercises that real local kernel through the API. Requests do not download ephemeris data.

## Independent NASA/JPL Horizons comparison

The CI container ran `scripts/validate_ephemeris_horizons.py` against the actual bundled DE440s kernel. It compared geocentric apparent ecliptic longitudes with NASA/JPL Horizons quantity 31 at two exact UTC epochs.

| Epoch (UTC) | Body | Absolute difference |
|---|---|---:|
| 1981-12-31 19:00 | Sun | 0.048 arcsec |
| 1981-12-31 19:00 | Moon | 0.050 arcsec |
| 1981-12-31 19:00 | Mercury | 0.048 arcsec |
| 1981-12-31 19:00 | Venus | 0.048 arcsec |
| 1981-12-31 19:00 | Mars | 0.049 arcsec |
| 1981-12-31 19:00 | Jupiter | 0.049 arcsec |
| 1981-12-31 19:00 | Saturn | 0.050 arcsec |
| 2026-12-09 00:00 | Sun | 0.047 arcsec |
| 2026-12-09 00:00 | Moon | 0.043 arcsec |

All **9 of 9** comparisons passed the configured 30 arcsecond tolerance; the maximum observed difference was **0.050 arcsecond**. The first epoch is the app's Kanpur birth-chart fixture (1982-01-01 00:30 Asia/Kolkata). The second epoch checks a modern date.

This comparison validates the tropical apparent planetary-longitude path only. It does not certify the sidereal conversion, Lahiri ayanamsa, lunar-node convention, ascendant/house calculations, Panchang observance rules or every divisional-chart tradition.

## Declared implementation scope and remaining limits

The current v1 engine implementation includes:
- D1/Rashi chart and all 16 configured Shodashvarga outputs
- Lagna and whole-sign house placements
- Vimshottari Mahadasha, Antardasha and Pratyantardasha
- Five-limb Panchang output, sunrise/sunset and transition-time fields
- Sidereal Graha Gochar snapshots and date-range API
- Explicit engine provenance, fallback/error reporting and no-store behavior for these endpoints

The following are still disclosed limitations, not hidden or silently approximated as certified features:
- Lahiri/Chitrapaksha is a linear approximation, not an authoritative implementation.
- Rahu/Ketu are mean nodes, not true nodes.
- Ascendant uses GAST/GMST with IAU 2006 mean obliquity; nutation/true obliquity and alternate house systems are not implemented.
- Houses are whole-sign.
- Sunrise/sunset uses a standard unobstructed horizon; terrain and buildings are not modeled.
- Panchang transition timing uses the selected ephemeris but still depends on the approximate ayanamsa; regional observance and Acharya validation remain outstanding.
- Retrograde status is not calculated because planetary velocity is not part of the current chart response.
- Varga conventions, dignity/friendship rules and Dasha year-length convention still need review against a named authoritative Jyotish reference.

## Completion decision

**Coding scope and automated engineering validation for the current Kundali Engine v1 are complete.** The real DE440s production path and tropical planetary longitudes now have a successful independent Horizons comparison.

This is not a claim of 100% bug-free software, complete coverage of every Jyotish discipline, or certified ritual/astrological correctness. The API itself reports `certified_vedic_engine: false`. Keep these limitations visible in the product until the remaining tradition-specific reviews and calculations are implemented and independently verified.
