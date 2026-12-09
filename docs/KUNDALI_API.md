# Kundali, Panchang and Gochar API

This document describes the calculation endpoints currently wired to the in-app Jyotish modules. These endpoints do not persist birth details.

## Calculation engines

All relevant endpoints accept `auto`, `approximate`, or `jpl`.

- `approximate`: dependency-free low-precision orbital approximation.
- `jpl`: requires a locally installed DE440s kernel and Skyfield. Requests never download the kernel.
- `auto`: selects JPL only when both the local kernel and Skyfield are present; if JPL initialization or supported event calculations fail, it reports the affected approximate fallback instead of silently claiming JPL precision.

The current sidereal conversion is a named linear Lahiri-like approximation, not an authoritative Lahiri implementation. Rahu/Ketu use the mean lunar node and are exactly opposite. True-node calculations are not implemented. Ascendant calculations use IAU 2006 mean obliquity without nutation and whole-sign houses. JPL sunrise/sunset uses a standard unobstructed horizon.

## Birth chart — `POST /api/kundli/calculate`

Request:

```json
{
  "birth_date": "1982-01-01",
  "birth_time": "00:30",
  "latitude": 26.4499,
  "longitude": 80.3319,
  "timezone": "Asia/Kolkata",
  "engine": "auto"
}
```

The response includes:
- D1/Rashi planets, sign degrees, nakshatra/pada, Lagna, whole-sign houses and calculation metadata.
- D1 plus the complete 15 divisional charts that make up the implemented Shodashvarga set: D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D27, D30, D40, D45 and D60.
- Vimshottari Mahadasha, Antardasha and Pratyantardasha, using the explicitly declared 365.2425-day year convention.
- Birth-instant Panchang and five-limb data.
- Sign-level dignity and natural seven-planet friendship data, with scope limitations.
- Ephemeris, ayanamsa, node, obliquity and data-retention metadata.

`POST /api/jyotish/advanced` returns the same unified payload.

## Daily Panchang — `GET /api/panchang/calculate`

Required query parameters: `date` (YYYY-MM-DD), `latitude`, and `longitude`. Optional: `timezone_name` (default `Asia/Kolkata`), `engine` (default `auto`), and `time`.

- If `time` is omitted, the calculation is anchored at local sunrise.
- If sunrise is unavailable for the location/date, local noon is used and the fallback is identified in `day_boundary`.
- If `time` is supplied, the response is calculated at that exact local instant.
- The response includes Tithi, Vara, Nakshatra, Yoga, Karana, sunrise/sunset and available limb-transition times.

## Transit range — `POST /api/jyotish/transits`

Request:

```json
{
  "start_date": "2026-12-09",
  "start_time": "00:00",
  "end_date": "2026-12-16",
  "end_time": "23:59",
  "timezone": "Asia/Kolkata",
  "step_days": 1,
  "engine": "auto",
  "natal_lagna_sidereal_longitude": 123.45,
  "natal_moon_sidereal_longitude": 210.12
}
```

The response contains bounded sidereal Gochar snapshots, optionally including whole-sign house counts from the supplied natal Lagna and Moon. The range is limited to ten years and 500 snapshots. Auto mode can fall back to the dependency-free engine if a JPL range calculation fails. Retrograde status is not inferred because the current position payload does not provide planetary velocity.

## Accuracy and use

Coding availability is not a certification of astronomical accuracy or a regional Panchang tradition. Independent ephemeris comparisons, varga-boundary review, regional sunrise/Panchang comparisons and expert convention review remain necessary before release claims. Do not use approximate outputs as the sole basis for medical, legal, financial or other high-impact decisions.
