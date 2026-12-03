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


## Ascendant cross-check

The optional integration test `test_optional_jpl_tropical_ascendant_against_usno_sidereal_time_reference` independently checks the Skyfield apparent-GAST ascendant against the U.S. Naval Observatory approximate GMST recipe at 1982-01-01 00:00 UT, Kanpur coordinates (26.4499 N, 80.3319 E). The expected tropical ascendant from the independent recipe is approximately 79.3831 degrees. A 0.03-degree tolerance accommodates apparent-versus-mean sidereal-time and compact obliquity differences.

- USNO sidereal time method: https://aa.usno.navy.mil/faq/GAST
- USNO approximate solar coordinates / obliquity: https://aa.usno.navy.mil/faq/sun_approx

This checks the tropical horizon intersection only. The Lahiri ayanamsa, sidereal ascendant, whole-sign house assignment and regional Jyotish conventions remain separate validation items.


## Lahiri conversion and whole-sign house invariant tests

Two deterministic unit tests additionally verify that the implemented Lahiri-style approximation is invariant for two timezone representations of the same instant, and that a supplied tropical ascendant is converted by subtracting that approximation before assigning the sidereal Lagna sign and twelve whole-sign houses.

The Lahiri unit test anchors the mean value to 23°14′43.89″ at 21 March 1956, 00:00 TT. Swiss Ephemeris gives the corresponding UT Julian day as 2435553.499636440 (ΔT 31.411589 s). This is distinct from the ICRC true value 23°15′00″, which includes nutation. The implementation advances the mean anchor with a compact linear precession rate (50.290966 arcseconds/year); it deliberately omits nutation and the full Swiss Ephemeris sidereal-mode algorithm. This is an epoch-anchored approximation, not an independent reproduction of Swiss Ephemeris output. The sidereal Lagna and whole-sign tests remain implementation-consistency checks; an independently computed full chart fixture is still required.
