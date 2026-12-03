# Jyotish external planetary-position reference check

## Purpose

The optional DE440s/Skyfield adapter should be checked against a separately published geocentric sidereal ephemeris, not only against internal invariants.

## Reference fixture

- Publisher: Astrodienst / Swiss Ephemeris
- Document: *Sidereal Ephemeris for the year 1982*
- Convention: geocentric, sidereal Lahiri
- Epoch: 1982-01-01 00:00 UT
- Published reference: https://www.astro.com/swisseph/slae50/slae__50_1950.pdf
- Page: January 1982 table (PDF page 194 / document page shown in the PDF)
- Values are transcribed from the printed sign-degree-minute table. Several bodies are rounded to whole arcminutes.

The optional integration test compares Sun, Moon, Mercury, Venus, Mars, Jupiter and Saturn after the project's Lahiri conversion. A 0.15-degree angular tolerance allows for table rounding and small differences in apparent-position/frame conventions. This is a regression check, not a claim of certified astronomical accuracy.

## How to run

Install `backend/requirements-astronomy.txt`, place the DE440s kernel at the configured `JPL_EPHEMERIS_PATH` (or the repository's default kernel path), then run:

```bash
pytest -q tests/test_api.py -k optional_jpl_positions_against_published_lahiri_reference
```

If Skyfield or the local kernel is absent, the test is skipped. CI must not report this optional integration test as passed unless it actually ran.

## Remaining validation limits

- The reference table is rounded and is not an authoritative JPL Horizons output.
- The project's Lahiri ayanamsa remains approximate.
- Rahu/Ketu use the project's mean-node model and are not included in this comparison.
- Ascendant, houses, divisional charts, Panchang conventions and transition times need separate independent references and regional review.
- A single epoch is a regression anchor, not a comprehensive validation across centuries or all birth-time edge cases.
