# Kundali Engine Accuracy Register

Last reviewed: 2026-12-08

This register separates implemented calculations from items that are not yet independently validated. A passing software test suite proves code behavior against its tests; it does not prove astronomical or Jyotish accuracy.

## Current implemented scope

- Tropical planetary longitudes can be supplied by the optional local NASA/JPL DE440s + Skyfield adapter. The ephemeris file is not silently downloaded at request time.
- The DE440s adapter returns geocentric apparent tropical ecliptic longitudes for Sun, Moon, Mercury, Venus, Mars, Jupiter and Saturn.
- The optional DE440s kernel is not bundled in the repository. `scripts/download_ephemeris.py` fetches it explicitly and now checks the exact 32,726,016-byte size and pinned SHA-256 before accepting it; a failed verification removes the invalid file. Official kernel source: https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp.
- Rahu/Ketu are mean-node approximations, not true nodes.
- Sidereal conversion currently uses a linear Lahiri approximation anchored at J2000. It is not a complete implementation of the Lahiri/Chitrapaksha model, nutation, or a certified sidereal ephemeris.
- The current divisional-chart API exposes D1 plus the implemented varga mappings. D1 is a sign chart, not a Bhava Chalit chart.
- D60 (Shashtiamsha) sign mapping now starts from Aries for odd natal signs and Libra for even natal signs, with half-degree segment boundaries. The API currently returns the divisional sign only; it does not expose the separate sequence of the 60 amsha names. This convention still requires independent reference-chart verification.
- Vimshottari periods are calculated from the Moon's nakshatra and are only as reliable as the supplied lunar longitude and chosen dasha conventions.
- Local birth-time parsing now rejects nonexistent and ambiguous daylight-saving wall times rather than silently selecting an instant.

## Accuracy blockers — do not mark launch-certified yet

1. **Lahiri ayanamsa:** replace or independently validate the current linear approximation against a precisely specified standard (e.g. Lahiri/Chitrapaksha, with nutation convention stated) and dated golden-reference fixtures.
2. **True/mean nodes:** select and document the node convention; compare the implementation against independent reference values.
3. **Ascendant and houses:** independently validate sidereal time, obliquity, refraction/topocentric assumptions where relevant, and the selected house system.
   - Current JPL-mode ascendant path uses Skyfield GAST plus east-positive observer longitude (LAST), approximate date obliquity, and explicitly selects the eastern/rising horizon intersection (the descending intersection is 180 degrees opposite). The spherical transform is checked against a separate numerical 3D horizon-intersection test over multiple latitudes and sidereal angles; this does not replace dated end-to-end golden charts. Whole-sign house assignment is an explicit convention, not Bhava Chalit.
   - The dependency-free approximate mode now selects the same eastern/rising intersection, but uses low-precision GMST and approximate obliquity; matching the geometric convention does not make its astronomical inputs equivalent to the JPL/Skyfield path.
   - Formula reference: https://www.astro.com/swisseph/Table_Arctic_Placidus_readme.pdf (Ascendant formula); time-scale reference: https://aa.usno.navy.mil/downloads/reports/Kaplan2005b.pdf (LAST = GAST + longitude).
4. **Varga conventions:** verify each implemented D-chart mapping against a documented Parashari/Jyotish reference. A mapping test only proves the encoded rule, not that the chosen tradition is universally accepted.
5. **Dasha conventions:** validate nakshatra boundary handling, year length, and nested period boundaries against independent fixtures.
6. **End-to-end golden charts:** add date/time/location fixtures with explicit timezone, coordinates, ephemeris, ayanamsa mode, node mode, house system, expected values, tolerance, and provenance.

## Dependency and licensing decision

Swiss Ephemeris documents Lahiri sidereal modes and can provide a useful independent comparison implementation. However, the Swiss Ephemeris and its Python bindings use a dual licensing model (AGPL-3.0 or a commercial/professional license). Under the AGPL option, the project may need to be distributed under AGPL or a compatible license. Do not add this dependency to a commercial/proprietary release until the project owner has explicitly selected and reviewed the applicable license. Do not silently change the project's license.

Official references:
- Swiss Ephemeris sidereal mode and ayanamsa API: https://www.astro.com/swisseph/swephprg.htm
- Swiss Ephemeris Lahiri/Chitrapaksha documentation: https://www.astro.com/swisseph/
- pyswisseph licensing and project documentation: https://github.com/astrorigin/pyswisseph

## Release gate

Do not describe this engine as 100% accurate, certified, or launch-ready for consequential decisions until the blockers above have been resolved, independent reference fixtures pass within documented tolerances, and the exact production ephemeris/data assets are present and verified. CI green status alone is not an accuracy certificate.
