# Ashtakoota (Guna Milan) implementation specification

Status: engineering specification only. This document does NOT claim that an Ashtakoota calculator has been implemented or validated.

## Goal

Add a deterministic, auditable 36-point Ashtakoota comparison using the bride's and groom's sidereal Moon nakshatra and Moon rashi produced by the same birth-chart calculation pipeline. Return all eight koota scores, their maxima, the total, the convention profile, and input provenance. Do not infer or silently substitute missing birth times, locations, ayanamsa, or Moon positions.

## Required inputs and provenance

- Two complete birth inputs: local date, local time, IANA timezone, latitude, longitude.
- Calculate each Moon longitude using the selected ephemeris and ayanamsa already declared by the kundali engine.
- Derive nakshatra (0–26), pada (1–4), and sidereal rashi (0–11) from the unrounded longitude. Preserve the raw longitude and calculation metadata.
- Reject invalid coordinates, unknown timezones, non-finite longitudes, and missing required birth fields.
- If the engine falls back to its low-precision starter ephemeris, propagate that limitation into the match result and mark the result non-certified.

## Eight kootas and score maxima

| Koota | Maximum |
|---|---:|
| Varna | 1 |
| Vashya | 2 |
| Tara / Dina | 3 |
| Yoni | 4 |
| Graha Maitri | 5 |
| Gana | 6 |
| Bhakoot / Rashi | 7 |
| Nadi | 8 |
| Total | 36 |

The score must be the sum of the eight returned component scores. Never hard-code a separate total.

## Rule modules

Each rule must be a separately testable pure function and must return a structured explanation (score, maximum, rule_id, inputs_used, explanation_hi, explanation_en).

1. Varna (1): derive Moon-rashi varna using a named, versioned convention table; apply the directional bride/groom comparison rule. Do not derive varna from Sun sign or name.
2. Vashya (2): map each Moon rashi to the selected vashya class and use a published, versioned pair-score matrix. Preserve the matrix source and version.
3. Tara (3): count inclusively from each person's birth nakshatra to the other's modulo 9; apply the selected auspicious/inauspicious tara groups in both directions. Test the exact 9-nakshatra cycle and boundary behavior.
4. Yoni (4): map all 27 nakshatras to the selected animal yoni and use a versioned compatibility matrix. Do not invent or infer animal classes.
5. Graha Maitri (5): map Moon rashis to their lords and use a versioned natural-friendship relationship matrix. Define neutral/friend/enemy scoring explicitly and test symmetry.
6. Gana (6): map all 27 nakshatras to Deva, Manushya, or Rakshasa and use an explicit versioned directional matrix. Avoid simplistic blanket statements about people.
7. Bhakoot (7): compute the signed rashi distance in both directions; apply a named tradition's permitted and prohibited pair rules, including documented exception/cancellation handling. Never silently apply exceptions.
8. Nadi (8): map all 27 nakshatras to Adi, Madhya, or Antya using a versioned table. Same-nadi scoring and any exception must be explicit and separately disclosed.

## Convention governance (release blocker)

Traditional tables and exception rules can differ across regional and textual traditions. Before implementation is marked validated, select and document one internally consistent convention profile with traceable public references and an independent domain review. Store the profile ID and version in every result. Do not mix tables from incompatible traditions to force a desired score.

The engine must not present a single score as universally authoritative. A result must say which convention profile was used and disclose unresolved differences. If a verified table/source is unavailable, return a clear unsupported/not-validated status rather than guessed scores.

## API contract proposal

Add POST /api/jyotish/guna-milan accepting:
- groom: complete birth input object
- bride: complete birth input object
- optional convention_profile_id (must resolve to an installed, versioned profile; reject unknown IDs)

Return:
- status: calculated_non_certified or not_validated
- convention_profile: ID, version, source references
- groom_chart and bride_chart: Moon longitude, rashi, nakshatra, pada, engine/ephemeris/ayanamsa provenance
- kootas: exactly eight named records with score and maximum
- total_score, total_maximum (36)
- limitations_hi and limitations_en

No birth data should be persisted by this endpoint unless a separate, explicit consent-based storage feature is designed.

## Mandatory tests before enabling the endpoint

- Table completeness: exactly 12 rashis and 27 nakshatras where applicable; no duplicate or missing keys.
- Each component's range: 0 <= score <= its maximum; total equals component sum and cannot exceed 36.
- Known reference vectors approved by the selected convention reviewer for every koota and the full total.
- Directional cases tested in both orders; symmetry tested only where the selected rule is symmetric.
- Nakshatra and rashi boundaries tested immediately before, exactly at, and immediately after each boundary.
- Invalid/missing birth data, timezone, coordinates, ephemeris failure, and unsupported convention profile return safe validation errors.
- Tests prove that low-precision fallback is never labelled certified.
- API tests verify no persistence and complete provenance disclosure.
- Independent review of all tables and reference vectors is required; passing software tests alone is not domain certification.

## Release gate

Do not call Guna Milan complete, accurate, or launch-ready until the convention profile, all eight verified tables/rules, independent reference vectors, endpoint tests, and end-to-end real-birth-data checks pass. The 36-point score is a traditional compatibility convention, not a scientific prediction and not a basis for consequential relationship decisions.