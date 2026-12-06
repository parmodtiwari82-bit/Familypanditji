# Independent Jyotish golden-reference fixtures

This directory is reserved for independently generated reference charts used to
validate the in-app calculation engine. **Do not populate expected values from
Family Pandit Ji itself or from an unrecorded web calculator.**

## Fixture contract

- Validate fixture files against `schemas/jyotish-golden-reference.schema.json`.
- Record exact local birth datetime, IANA timezone, coordinates and corresponding UTC instant.
- Record the independent software/version, ephemeris, zodiac, ayanamsa, house system,
  generation timestamp and source URL.
- Store sidereal longitudes in degrees in the range [0, 360), along with Ascendant,
  Moon nakshatra/pada and (when available) D9 placements.
- Set `validation_status` to `approved_for_regression` only after a second reviewer
  verifies the source settings and values.
- Choose tolerances before comparing the app output; do not widen tolerances merely
  to make a failing calculation pass.
- Keep separate fixtures for nakshatra/pada and sign-boundary cases. A birth-time
  boundary fixture must include the exact UTC instant and timezone conversion.

## Initial target fixtures

1. Kanpur: 1982-01-01 00:30 Asia/Kolkata (user acceptance fixture).
2. Kanpur: 1990-12-10 00:40 Asia/Kolkata (second acceptance fixture).
3. At least one independently sourced boundary fixture near a Moon nakshatra/pada
   transition.

No expected planetary values are included yet. These must be obtained from a
documented independent reference and reviewed before becoming regression truth.
Schema compliance alone is not an astronomical accuracy claim.
