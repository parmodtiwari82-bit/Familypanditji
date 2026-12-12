# Kundali engine release gates

This checklist is a release blocker list, not a claim of certification. A passing software test suite proves only the tested software properties.

## Current calculation boundaries

- JPL DE440s supplies geocentric apparent tropical longitudes for the supported bodies.
- The current sidereal conversion uses the project's approximate Lahiri formula. It is not an independently validated Lahiri implementation.
- Rahu/Ketu use mean lunar nodes; this is a convention choice, not true-node output.
- The ascendant and house calculation retain documented approximations. Whole-sign houses are a presentation/calculation convention.
- Ashtakoota scoring follows the pinned Panchang-derived North Indian rule tables. Regional and lineage-specific variants may differ.

## Required gates before describing results as verified

1. **Ayanamsa reference comparison:** Compare multiple dates (including the project acceptance birth dates) against an independently sourced, licensed Lahiri implementation. Record reference name/version, settings, UTC instant, tropical longitude, ayanamsa, sidereal longitude, and angular error for every body. Do not silently replace the current formula until licensing and reference conventions are reviewed.
2. **Astronomical convention lock:** Explicitly choose mean or true nodes, apparent or astrometric positions, geocentric or topocentric Moon, and house system. Expose those choices in provenance.
3. **Ascendant validation:** Compare local sidereal time, obliquity, ascendant, and house cusps against an independent reference over multiple latitudes, longitudes, dates, and times, including high-latitude edge cases.
4. **Birth-input validation:** Test timezone/DST handling, invalid dates/times, coordinates, midnight boundaries, and date rollover. Preserve the entered local time and resolved UTC instant in the response provenance (without persisting birth data).
5. **Ashtakoota rule review:** Have the scoring tables, directional rules, exceptions, and cancellation behavior reviewed against a named reference tradition. Keep cancellations separate from the raw score and explain them.
6. **End-to-end couple acceptance:** Run the pair acceptance script against the actual API and inspect both complete charts, Moon nakshatra/pada, all eight koot rows, total out of 36, warnings, and provenance. Do not commit personal birth details or generated personal chart output to the repository or CI logs.
7. **Release evidence:** Attach reproducible test output and record the exact commit tested. CI green alone does not satisfy gates 1–6.

## User-facing wording until all gates pass

Use “calculated estimate” and show the engine/convention limitations. Do not say “100% accurate,” “certified,” or imply that a high-precision JPL ephemeris by itself certifies a Vedic chart or matching result.

## Current status

The repository CI has passed for the frontend/API and bundled ephemeris smoke checks on the previously recorded commit. Independent Lahiri validation, tradition review, and the user's actual end-to-end couple acceptance remain outstanding. This file must be updated only when new evidence is produced.
