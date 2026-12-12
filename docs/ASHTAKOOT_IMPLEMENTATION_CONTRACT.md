# Ashtakoota Guna Milan — implementation contract

Status (2026-12-12): offline scoring core and FastAPI `/api/kundli/match` integration are present on this feature branch. CI run `48960843678` on head `6b824482217496b574fa1e74f7552f6dab3fbc7a` passed both the backend test job and production container build/smoke job. A follow-up commit aligns the API's `scoring_table_version` provenance value with the exact hybrid convention identifier; that commit is awaiting its own CI run. Automated/synthetic-data verification only; independent traditional reference fixtures and a private real two-person chart comparison remain pending. A private local acceptance runner is available at `tools/kundali_pair_acceptance.py`; it accepts birth data only as runtime arguments, calls the local `/api/kundli/match` endpoint, validates all eight koot records and score arithmetic, and prints provenance/limitations without writing birth data to disk. This is automated/synthetic-data verification only; independent traditional reference fixtures and a private real two-person chart comparison remain pending.

## Scope and current implementation boundary
The API calculates each chart's Moon position locally and passes 0-based rashi and nakshatra indices to the deterministic scoring module. The scoring module accepts rashi/nakshatra indices and an optional sidereal Moon longitude. When longitude is supplied, the scorer validates that the derived rashi, nakshatra and any supplied pada agree with it. Full chart/ephemeris provenance is still not represented as a complete versioned object. The API response now includes a versioned `calculation_provenance` object with the selected scoring convention/table version, the tropical-minus-approximate-Lahiri conversion, explicit unvalidated ayanamsa status, each person's astronomy engine metadata, and `vedic_certification: false`. This improves traceability but does not independently validate the astronomy or traditional tables.

**Known scoring limitations:** (1) Vashya now uses Moon longitude to split Sagittarius at 15° (Manava/Chatushpada) and Capricorn at 15° (Chatushpada/Jalachara), then applies the pinned 5×5 category matrix. Inputs without longitude retain the legacy whole-sign fallback and explicitly disclose that fallback. The 15° split is supported by the cited Muhurta Chintamani commentary summary; published matrices and directional conventions still vary and require an Acharya-approved golden fixture before certification; (2) Nadi exceptions are now reported as cancellation notes for same-rashi/different-nakshatra or same-nakshatra/different-rashi pairs, while the raw Nadi score remains 0/8; the different-pada exception is disclosed but not auto-applied because traditions differ; (3) other cancellation rules remain a limited subset and have not been independently reviewed against the selected textual tradition; (4) the current table set has exhaustive range/structure tests but not independent oracle fixtures for all 324 × 324 input pairs. Do not describe the current score as traditionally certified.

The matching module must not recalculate astronomy or silently substitute approximate positions. The scorer's longitude consistency check is not an independent validation of the upstream ephemeris or ayanamsa. The API can select the approximate or JPL engine; the response must disclose which engine was used and that the approximate Lahiri ayanamsa and Vedic convention set are not certified.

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
- Test all 27 nakshatras, all 12 rashis and boundary longitudes on both sides of every nakshatra/rashi boundary, including the 15° Sagittarius and Capricorn Vashya splits.
- Test directionality by swapping groom and bride where the relevant koota is asymmetric.
- Test all 324 x 324 possible rashi/nakshatra combinations (12 rashis × 27 nakshatras per chart) (including straddling nakshatras) against independently pinned reference fixtures.
- Assert each koota stays within its maximum and the total equals the sum of the eight scores and stays in [0, 36].
- Keep the selected tradition/table version explicit: published tables differ, particularly for Vashya, Yoni and Gana.

## Convention and source notes

The implementation should pin one documented North-Indian table set rather than blend rules from different calculators. The current implementation is an explicitly versioned derived convention, not a byte-for-byte or rule-for-rule copy of any one upstream engine: the base Varna/Tara/Yoni/Graha Maitri/Gana/Bhakoot/Nadi tables are adapted from panchang 5.4.0; Vashya adds the cited Muhurta Chintamani 15-degree Sagittarius/Capricorn subdivisions on top of the five-category matrix; raw dosha scores remain unchanged and cancellations are disclosed separately. This hybrid must be approved as a named Family Pandit Ji convention before it is called tradition-certified. Other published traditions differ, so do not describe the hybrid as a universal classical standard.

- Muhurta Chintamani 6.21/6.23 commentary, eight weights and Vashya sign subdivisions (secondary transcription/summary; table notes its own convention): https://astrotathya.com/matching/koota and https://astrotathya.com/matching/koota/vashya
- Comparative methodology and explicit table-variation notes: https://thetelugucalendar.com/marriage-matching/method/
- MIT-licensed panchang reference implementation and documented Ashtakoota/Yoni conventions: https://github.com/ishankgupta95/panchang and https://dharmagya.app/docs/panchang/matching-doshas

External sources are methodology references only. Runtime calculations must be local/offline and must not call these sites.
\n\n## Private two-chart acceptance runner\n\nRun the local API first, then execute `python tools/kundali_pair_acceptance.py` with `--groom-date`, `--groom-time`, `--bride-date`, `--bride-time`, `--latitude`, and `--longitude`. Optional flags are `--api-url`, `--timezone`, `--engine` (`auto`, `approximate`, `jpl`), and `--gana-cancellation`. Supply private birth details only in the local terminal; never add them to a public issue, PR, CI fixture, or repository file. The script validates response shape and score arithmetic; it does not independently validate the astronomical model or selected Jyotish tradition.\n