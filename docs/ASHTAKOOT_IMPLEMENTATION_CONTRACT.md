# Ashtakoota Guna Milan — implementation contract

Status: initial offline scoring core and unit-test suite added on the feature branch. API integration, full regression execution and chart-to-chart end-to-end validation remain pending.

## Scope

Implement North-Indian Ashtakoota matching from two already-calculated natal Moon positions. Each chart must supply the sidereal Moon longitude (0 <= longitude < 360), the selected ayanamsa/model provenance, and the birth-data provenance. The matching module must not recalculate astronomy or silently substitute approximate positions.

The module derives each Moon's rashi, nakshatra and pada from the same sidereal-longitude conventions used by `vedic_calc.py`. Vashya tables that depend on sign subdivisions must receive the exact Moon longitude, not just a sign index.

## Eight kootas and maximum points

| Koota | Maximum | Inputs |
|---|---:|---|
| Varna | 1 | Groom and bride Moon signs |
| Vashya | 2 | Groom and bride Moon signs/degrees |
| Tara (Dina) | 3 | Groom and bride birth nakshatras |
| Yoni | 4 | Groom and bride birth nakshatras |
| Graha Maitri | 5 | Lords of both Moon signs |
| Gana | 6 | Groom and bride birth nakshatras |
| Bhakoot (Rashi) | 7 | Groom and bride Moon signs |
| Nadi | 8 | Groom and bride birth nakshatras |
| **Total** | **36** | |

## Required output

Return a stable, machine-readable object containing:
- convention identifier/version and source/table provenance;
- groom and bride Moon sign, longitude, nakshatra and pada;
- eight named koota records, each with raw score, maximum, compared attributes and a short explanation;
- total score, maximum 36, and a score-band label that is descriptive only;
- separately reported Nadi, Bhakoot and Gana dosha indicators;
- cancellation/parihara records with the exact rule and required evidence;
- limitations and warnings.

Never silently add cancellation points to the raw score. Preserve raw points and report any accepted cancellation separately. Do not issue a deterministic verdict about the success/failure of a marriage.

## Validation requirements

- Reject booleans, strings, NaN, infinity and out-of-range longitudes.
- Reject missing Moon data and inconsistent chart provenance.
- Test all 27 nakshatras, all 12 rashis and boundary longitudes on both sides of every nakshatra/rashi boundary.
- Test directionality by swapping groom and bride where the relevant koota is asymmetric.
- Test all 36 x 36 possible rashi/nakshatra combinations (including straddling nakshatras) against independently pinned reference fixtures.
- Assert each koota stays within its maximum and the total equals the sum of the eight scores and stays in [0, 36].
- Keep the selected tradition/table version explicit: published tables differ, particularly for Vashya, Yoni and Gana.

## Convention and source notes

The implementation should pin one documented North-Indian table set rather than blend rules from different calculators. The initial candidate is the Muhurta Chintamani-based table set described in the sources below. Before coding the lookup matrices, transcribe and independently review the full tables and store them as versioned data with fixtures.

- Muhurta Chintamani-based Ashtakoota overview and the eight weights: https://astrotathya.com/matching/koota
- Comparative methodology and explicit table-variation notes: https://thetelugucalendar.com/marriage-matching/method/
- MIT-licensed panchang reference implementation and documented Ashtakoota/Yoni conventions: https://github.com/ishankgupta95/panchang and https://dharmagya.app/docs/panchang/matching-doshas

External sources are methodology references only. Runtime calculations must be local/offline and must not call these sites.
