"""Advanced Jyotish derivations with explicit provenance and Vedic-convention limits.

Supplied tropical positions (for example, from the JPL DE440s adapter) are used
as-is. Without them, the dependency-free low-precision positions are used.
Both paths still rely on approximate Lahiri ayanamsa and need expert validation.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from math import floor, isfinite

from vedic_calc import (NAKSHATRAS, norm, nakshatra_name, nakshatra_pada, tropical_longitudes,
                       ayanamsa_lahiri_approx, ayanamsa_metadata, mean_node_longitudes, mean_node_metadata, calculate_kundli, sign_name)

DASHA_LORDS = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
DASHA_YEARS = {"Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7,
               "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17}
NAKSHATRA_SPAN = 360.0 / 27.0
NAVAMSA_SPAN = 30.0 / 9.0
DASHA_TOTAL = 120.0
YEAR_DAYS = 365.2425

# Classical seven-planet sign dignities; node dignities are deliberately omitted.
PLANETARY_DIGNITIES = {
    "Sun": {"exaltation": "मेष", "debilitation": "तुला", "own": ["सिंह"]},
    "Moon": {"exaltation": "वृषभ", "debilitation": "वृश्चिक", "own": ["कर्क"]},
    "Mars": {"exaltation": "मकर", "debilitation": "कर्क", "own": ["मेष", "वृश्चिक"]},
    "Mercury": {"exaltation": "कन्या", "debilitation": "मीन", "own": ["मिथुन", "कन्या"]},
    "Jupiter": {"exaltation": "कर्क", "debilitation": "मकर", "own": ["धनु", "मीन"]},
    "Venus": {"exaltation": "मीन", "debilitation": "कन्या", "own": ["वृषभ", "तुला"]},
    "Saturn": {"exaltation": "तुला", "debilitation": "मेष", "own": ["मकर", "कुम्भ"]},
}

NATURAL_FRIENDSHIPS = {
    "Sun": {"friends": ["Moon", "Mars", "Jupiter"], "enemies": ["Venus", "Saturn"], "neutral": ["Mercury"]},
    "Moon": {"friends": ["Sun", "Mercury"], "enemies": [], "neutral": ["Mars", "Jupiter", "Venus", "Saturn"]},
    "Mars": {"friends": ["Sun", "Moon", "Jupiter"], "enemies": ["Mercury"], "neutral": ["Venus", "Saturn"]},
    "Mercury": {"friends": ["Sun", "Venus"], "enemies": ["Moon"], "neutral": ["Mars", "Jupiter", "Saturn"]},
    "Jupiter": {"friends": ["Sun", "Moon", "Mars"], "enemies": ["Mercury", "Venus"], "neutral": ["Saturn"]},
    "Venus": {"friends": ["Mercury", "Saturn"], "enemies": ["Sun", "Moon"], "neutral": ["Mars", "Jupiter"]},
    "Saturn": {"friends": ["Mercury", "Venus"], "enemies": ["Sun", "Moon", "Mars"], "neutral": ["Jupiter"]},
}


def planetary_dignity(planet: str, sign: str) -> dict:
    """Return sign-level exaltation/debilitation/own-sign status only."""
    rules = PLANETARY_DIGNITIES.get(planet)
    if rules is None:
        return {"status": "not_assigned", "rule_scope": "classical_seven_planets_only"}
    if sign == rules["exaltation"] and sign in rules["own"]:
        status = "exalted_and_own_sign"
    elif sign == rules["exaltation"]:
        status = "exalted_sign"
    elif sign == rules["debilitation"]:
        status = "debilitated_sign"
    elif sign in rules["own"]:
        status = "own_sign"
    else:
        status = "other_sign_friendship_not_evaluated"
    return {
        "status": status,
        "exaltation_sign": rules["exaltation"],
        "debilitation_sign": rules["debilitation"],
        "own_signs": rules["own"],
        "rule_scope": "sign_level_only_exact_deep_exaltation_degrees_not_applied",
    }



def _validated_longitude(longitude: float) -> float:
    """Normalize a finite numeric longitude; reject booleans and malformed values."""
    if isinstance(longitude, bool) or not isinstance(longitude, (int, float)) or not isfinite(longitude):
        raise ValueError("longitude must be a finite number")
    return norm(float(longitude))


def _validate_birth_inputs(local_birth: datetime, latitude: float, longitude: float) -> None:
    """Validate birth datetime type and geographic coordinates before calculation."""
    if not isinstance(local_birth, datetime):
        raise ValueError("birth datetime must be a datetime instance")
    # Legacy library callers may pass naive datetimes; public API input is
    # always parsed through parse_local_datetime and is timezone-aware.
    if isinstance(latitude, bool) or not isinstance(latitude, (int, float)) or not isfinite(latitude) or not -90 <= latitude <= 90:
        raise ValueError("latitude must be a finite number between -90 and 90")
    if isinstance(longitude, bool) or not isinstance(longitude, (int, float)) or not isfinite(longitude) or not -180 <= longitude <= 180:
        raise ValueError("longitude must be a finite number between -180 and 180")


def _validated_position_map(positions: dict[str, float]) -> dict[str, float]:
    """Validate supplied tropical longitudes and require the Moon for Vimshottari."""
    if not isinstance(positions, dict) or not positions:
        raise ValueError("tropical positions must be a non-empty mapping")
    clean = {}
    for name, value in positions.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("planet names must be non-empty strings")
        clean[name] = _validated_longitude(value)
    required = {"Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn"}
    missing = required - clean.keys()
    if missing:
        raise ValueError(
            "tropical positions must include Moon and all seven classical planets; missing: "
            + ", ".join(sorted(missing))
        )
    return clean


def navamsa_sign(longitude: float) -> str:
    """Return D9 sign through the shared Shodashvarga mapping implementation."""
    return divisional_sign(longitude, 9, "navamsa")


def _add_elapsed_days(moment: datetime, days: float) -> datetime:
    """Add an elapsed duration in UTC, then express the result in birth timezone."""
    return (moment.astimezone(timezone.utc) + timedelta(days=days)).astimezone(moment.tzinfo)


def _contains_instant(start: datetime, end: datetime, instant: datetime) -> bool:
    """Compare period boundaries as absolute instants, not wall-clock labels."""
    target = instant.astimezone(timezone.utc)
    return start.astimezone(timezone.utc) <= target < end.astimezone(timezone.utc)


def _period_record(lord: str, start: datetime, end: datetime, duration_years: float, birth: datetime) -> dict:
    return {
        "lord": lord,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "duration_years_approx": round(duration_years, 6),
        "active_at_birth": _contains_instant(start, end, birth),
    }


def _subperiods(start: datetime, parent_lord: str, parent_years: float,
                birth: datetime, depth: int, parent_end: datetime | None = None) -> list[dict]:
    """Return proportional subperiods whose final boundary exactly matches the parent."""
    first_index = DASHA_LORDS.index(parent_lord)
    cursor = start
    result = []
    for offset in range(9):
        lord = DASHA_LORDS[(first_index + offset) % 9]
        years = parent_years * DASHA_YEARS[lord] / DASHA_TOTAL
        end = (parent_end if offset == 8 and parent_end is not None
               else _add_elapsed_days(cursor, years * YEAR_DAYS))
        item = _period_record(lord, cursor, end, years, birth)
        if depth == 1:
            item["pratyantardashas"] = _subperiods(cursor, lord, years, birth, 2, parent_end=end)
        result.append(item)
        cursor = end
    return result


def calculate_vimshottari(local_birth: datetime, moon_sidereal_longitude: float,
                          uses_supplied_ephemeris: bool = False) -> dict:
    """Build Mahadasha, Antardasha and Pratyantardasha dates from the birth Moon."""
    if not isinstance(local_birth, datetime):
        raise ValueError("birth datetime must be a datetime instance")
    if local_birth.tzinfo is None or local_birth.utcoffset() is None:
        # Explicit deterministic compatibility convention for direct library calls.
        local_birth = local_birth.replace(tzinfo=timezone.utc)
    moon = _validated_longitude(moon_sidereal_longitude)
    # Add a tiny degree-scale tolerance so mathematically exact nakshatra boundaries
    # are assigned to the new nakshatra despite binary floating-point rounding.
    nak_index = min(26, int((moon * 27.0 + 1e-10) // 360.0))
    lord_index = nak_index % 9
    progress = max(0.0, min(1.0, (moon - nak_index * NAKSHATRA_SPAN) / NAKSHATRA_SPAN))
    first_lord = DASHA_LORDS[lord_index]
    first_balance = DASHA_YEARS[first_lord] * (1.0 - progress)
    elapsed_first_years = DASHA_YEARS[first_lord] - first_balance
    first_md_origin = _add_elapsed_days(local_birth, -elapsed_first_years * YEAR_DAYS)
    cursor = local_birth
    periods = []
    for offset in range(9):
        lord = DASHA_LORDS[(lord_index + offset) % 9]
        years = first_balance if offset == 0 else float(DASHA_YEARS[lord])
        md_origin = first_md_origin if offset == 0 else cursor
        full_md_end = _add_elapsed_days(md_origin, float(DASHA_YEARS[lord]) * YEAR_DAYS)
        md_end = full_md_end if offset == 0 else _add_elapsed_days(cursor, years * YEAR_DAYS)
        period = {
            "lord": lord,
            # start/end describe the remaining period from birth for the first
            # Mahadasha, and the complete period for all subsequent Mahadashas.
            "start": cursor.isoformat(),
            "end": md_end.isoformat(),
            "duration_years_approx": round(years, 4),
            "full_start": md_origin.isoformat(),
            "full_end": full_md_end.isoformat(),
            "full_duration_years_approx": round(float(DASHA_YEARS[lord]), 4),
            "is_birth_balance": offset == 0,
            "active_at_birth": cursor <= local_birth < md_end,
            "antardashas": _subperiods(md_origin, lord, float(DASHA_YEARS[lord]), local_birth, 1, parent_end=full_md_end),
        }
        periods.append(period)
        cursor = md_end
    birth_md = next(p for p in periods if _contains_instant(datetime.fromisoformat(p["start"]), datetime.fromisoformat(p["end"]), local_birth))
    birth_ad = next(a for a in birth_md["antardashas"] if _contains_instant(datetime.fromisoformat(a["start"]), datetime.fromisoformat(a["end"]), local_birth))
    birth_pd = next(p for p in birth_ad["pratyantardashas"] if _contains_instant(datetime.fromisoformat(p["start"]), datetime.fromisoformat(p["end"]), local_birth))
    return {
        "system": "Vimshottari Mahadasha / Antardasha / Pratyantardasha",
        "year_convention": {
            "days_per_year": YEAR_DAYS,
            "model": "365.2425_day_mean_tropical_year",
            "status": "explicit_project_convention_not_universal_tradition",
        },
        "period_boundary_convention": "start_inclusive_end_exclusive",
        "birth_nakshatra": NAKSHATRAS[nak_index],
        "birth_nakshatra_lord": first_lord,
        "nakshatra_progress_fraction": round(progress, 6),
        "mahadasha_periods": periods,
        "birth_period": birth_md["lord"],
        "birth_antardasha": birth_ad["lord"],
        "birth_pratyantardasha": birth_pd["lord"],
        "calculation": ("vimshottari_dates_from_supplied_ephemeris_moon_longitude_with_approximate_lahiri_ayanamsa" if uses_supplied_ephemeris else "vimshottari_dates_from_low_precision_moon_longitude"),
    }


VARGA_METHODS = {
    2: "hora",
    3: "drekkana",
    4: "chaturthamsa",
    7: "saptamsa",
    9: "navamsa",
    10: "dashamsa",
    12: "dwadasamsa",
    16: "shodashamsa",
    20: "vimshamsa",
    24: "siddhamsa",
    27: "bhamsa",
    30: "trimsamsa",
    40: "khavedamsa",
    45: "akshavedamsa",
    60: "shashtiamsa",
}

# Unequal Parashari D30 divisions. Each tuple is (width in degrees, target sign index).
D30_SEGMENTS_ODD = (
    (5.0, 0), (5.0, 10), (8.0, 8), (7.0, 2), (5.0, 6),
)
D30_SEGMENTS_EVEN = (
    (5.0, 1), (7.0, 5), (8.0, 11), (5.0, 9), (5.0, 7),
)


def _varga_target_sign(rashi: int, division: int, part: int) -> int:
    """Return a Parashari varga sign index for the selected division segment."""
    if division == 2:
        if rashi % 2 == 0:
            return 4 if part == 0 else 3
        return 3 if part == 0 else 4
    if division == 3:
        return (rashi + (0, 4, 8)[part]) % 12
    if division == 4:
        return (rashi + 3 * part) % 12
    if division == 7:
        return (rashi + part) % 12 if rashi % 2 == 0 else (rashi + 6 + part) % 12
    if division == 9:
        if rashi % 3 == 0:
            start = rashi
        elif rashi % 3 == 1:
            start = (rashi + 8) % 12
        else:
            start = (rashi + 4) % 12
        return (start + part) % 12
    if division == 10:
        return (rashi + part) % 12 if rashi % 2 == 0 else (rashi + 8 + part) % 12
    if division == 12:
        return (rashi + part) % 12
    if division == 16:
        start = (0, 4, 8)[rashi % 3]
        return (start + part) % 12
    if division == 20:
        start = (0, 8, 4)[rashi % 3]
        return (start + part) % 12
    if division == 24:
        start = 4 if rashi % 2 == 0 else 3
        return (start + part) % 12
    if division == 27:
        start = (0, 3, 6)[rashi % 3]
        return (start + part) % 12
    if division == 30:
        segments = D30_SEGMENTS_ODD if rashi % 2 == 0 else D30_SEGMENTS_EVEN
        return segments[part][1]
    if division == 40:
        start = 0 if rashi % 2 == 0 else 6
        return (start + part) % 12
    if division == 45:
        start = (0, 4, 8)[rashi % 3]
        return (start + part) % 12
    if division == 60:
        start = 0 if rashi % 2 == 0 else 6
        return (start + part) % 12
    raise ValueError("unsupported varga division")


def divisional_position(longitude: float, division: int, method: str | None = None) -> dict:
    """Return the varga sign and within-sign longitude using Parashari mappings."""
    from vedic_calc import SIGNS
    value = _validated_longitude(longitude)
    if method is not None:
        if not isinstance(method, str) or method not in VARGA_METHODS.values():
            raise ValueError("unsupported varga method")
        method_division = next(number for number, name in VARGA_METHODS.items() if name == method)
        if division != method_division:
            raise ValueError(f"{method} requires division {method_division}")
    if isinstance(division, bool) or not isinstance(division, int) or division not in VARGA_METHODS:
        raise ValueError("unsupported varga division")
    rashi = int(value // 30)
    within_sign = value % 30
    if division == 30:
        segments = D30_SEGMENTS_ODD if rashi % 2 == 0 else D30_SEGMENTS_EVEN
        cursor = 0.0
        part = 0
        for index, (width, _target) in enumerate(segments):
            if within_sign < cursor + width or index == len(segments) - 1:
                part = index
                fraction = max(0.0, min(1.0, (within_sign - cursor) / width))
                break
            cursor += width
        target = _varga_target_sign(rashi, division, part)
        return {
            "rashi": SIGNS[target],
            "rashi_index": target,
            "degree_within_sign": round(fraction * 30.0, 8),
            "division_part": part + 1,
            "division_count": division,
            "source_longitude_degrees": round(value, 8),
        }
    part_width = 30.0 / division
    part = min(division - 1, int(within_sign / part_width))
    fraction = max(0.0, min(1.0, (within_sign - part * part_width) / part_width))
    target = _varga_target_sign(rashi, division, part)
    return {
        "rashi": SIGNS[target],
        "rashi_index": target,
        "degree_within_sign": round(fraction * 30.0, 8),
        "division_part": part + 1,
        "division_count": division,
        "source_longitude_degrees": round(value, 8),
    }




def calculate_graha_gochar(moment: datetime, tropical_override: dict[str, float] | None = None,
                           natal_lagna_sidereal_longitude: float | None = None,
                           natal_moon_sidereal_longitude: float | None = None) -> dict:
    """Calculate sidereal transit positions for the seven classical planets and mean nodes."""
    if not isinstance(moment, datetime) or moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError("transit moment must be a timezone-aware datetime")
    if tropical_override is None:
        tropical = tropical_longitudes(moment)
    else:
        tropical = _validated_position_map(tropical_override)
    if "Rahu" not in tropical or "Ketu" not in tropical:
        rahu, ketu = mean_node_longitudes(moment)
        tropical.setdefault("Rahu", rahu)
        tropical.setdefault("Ketu", ketu)
    natal_lagna = (_validated_longitude(natal_lagna_sidereal_longitude)
                   if natal_lagna_sidereal_longitude is not None else None)
    natal_moon = (_validated_longitude(natal_moon_sidereal_longitude)
                  if natal_moon_sidereal_longitude is not None else None)
    ayan = ayanamsa_lahiri_approx(moment)
    transits = {}
    for planet, tropical_longitude in tropical.items():
        sidereal_longitude = norm(tropical_longitude - ayan)
        item = {
            "sidereal_longitude_degrees": round(sidereal_longitude, 6),
            "rashi": sign_name(sidereal_longitude),
            "degree_within_sign": round(sidereal_longitude % 30.0, 6),
            "nakshatra": nakshatra_name(sidereal_longitude),
            "nakshatra_pada": nakshatra_pada(sidereal_longitude),
            "motion_status": "not_calculated_without_longitude_velocity",
        }
        if natal_lagna is not None:
            item["house_from_natal_lagna_whole_sign"] = (
                (int(sidereal_longitude // 30) - int(natal_lagna // 30)) % 12
            ) + 1
        if natal_moon is not None:
            item["house_from_natal_moon_whole_sign"] = (
                (int(sidereal_longitude // 30) - int(natal_moon // 30)) % 12
            ) + 1
        transits[planet] = item
    return {
        "moment_local": moment.isoformat(),
        "moment_utc": moment.astimezone(timezone.utc).isoformat(),
        "ayanamsa_model": ayanamsa_metadata(),
        "node_model": mean_node_metadata(),
        "transits": transits,
        "natal_reference": {"lagna_sidereal_longitude_degrees": natal_lagna, "moon_sidereal_longitude_degrees": natal_moon},
        "house_method": ("whole_sign_from_supplied_natal_reference" if natal_lagna is not None or natal_moon is not None else "not_calculated_no_natal_reference"),
        "accuracy_status": "approximate_sidereal_transits_not_tradition_certified",
    }


def calculate_transit_range(start: datetime, end: datetime, step_days: int = 1,
                            ephemeris_path: str | None = None,
                            natal_lagna_sidereal_longitude: float | None = None,
                            natal_moon_sidereal_longitude: float | None = None) -> dict:
    """Return bounded transit snapshots at a fixed UTC-day interval.

    The default path uses the dependency-free low-precision ephemeris. When a
    local ephemeris path is explicitly supplied, each snapshot uses DE440s.
    No ephemeris download is attempted by this function.
    """
    for label, moment in (("start", start), ("end", end)):
        if not isinstance(moment, datetime) or moment.tzinfo is None or moment.utcoffset() is None:
            raise ValueError(f"{label} must be a timezone-aware datetime")
    if isinstance(step_days, bool) or not isinstance(step_days, int) or not 1 <= step_days <= 365:
        raise ValueError("step_days must be an integer between 1 and 365")
    start_utc = start.astimezone(timezone.utc)
    end_utc = end.astimezone(timezone.utc)
    if end_utc < start_utc:
        raise ValueError("end must be at or after start")
    span_days = (end_utc - start_utc).total_seconds() / 86400.0
    if span_days > 3660:
        raise ValueError("transit range cannot exceed 10 years")
    moments = []
    cursor = start_utc
    step = timedelta(days=step_days)
    while cursor <= end_utc:
        moments.append(cursor)
        cursor += step
    if moments[-1] != end_utc:
        moments.append(end_utc)
    if len(moments) > 500:
        raise ValueError("transit range is limited to 500 snapshots; increase step_days")
    snapshots = []
    for utc_moment in moments:
        local_moment = utc_moment.astimezone(start.tzinfo)
        if ephemeris_path:
            from precision_ephemeris import calculate_tropical_longitudes
            tropical = calculate_tropical_longitudes(local_moment, ephemeris_path)
        else:
            tropical = tropical_longitudes(local_moment)
        snapshots.append(calculate_graha_gochar(
            local_moment, tropical,
            natal_lagna_sidereal_longitude=natal_lagna_sidereal_longitude,
            natal_moon_sidereal_longitude=natal_moon_sidereal_longitude,
        ))
    return {
        "start_local": start.isoformat(),
        "end_local": end.isoformat(),
        "step_days": step_days,
        "snapshot_count": len(snapshots),
        "engine": "jpl_de440s" if ephemeris_path else "free_low_precision",
        "snapshots": snapshots,
    }

def divisional_sign(longitude: float, division: int, method: str | None = None) -> str:
    """Map a sidereal longitude to its Parashari varga sign."""
    return divisional_position(longitude, division, method)["rashi"]


def calculate_divisional_charts(sidereal: dict[str, float]) -> dict:
    """Calculate the complete Shodashvarga set from validated sidereal positions."""
    if not isinstance(sidereal, dict) or not sidereal:
        raise ValueError("sidereal positions must be a non-empty mapping")
    clean = {name: _validated_longitude(value) for name, value in sidereal.items()
             if isinstance(name, str) and name.strip()}
    if len(clean) != len(sidereal):
        raise ValueError("planet names must be non-empty strings")
    charts = {
        "d1_rashi": {
            planet: {
                "rashi": sign_name(longitude),
                "degree_within_sign": round(norm(longitude) % 30.0, 8),
                "nakshatra": nakshatra_name(longitude),
                "nakshatra_pada": nakshatra_pada(longitude),
                "source_longitude_degrees": round(norm(longitude), 8),
            }
            for planet, longitude in clean.items()
        }
    }
    for division, method in VARGA_METHODS.items():
        charts[f"d{division}_{method}"] = {
            planet: divisional_position(longitude, division, method)
            for planet, longitude in clean.items()
        }
    return charts


def calculate_advanced_jyotish(local_birth: datetime, latitude: float, longitude: float,
                               tropical_override: dict[str, float] | None = None,
                               ascendant_sidereal_override: float | None = None) -> dict:
    """Return selected varga charts and a birth-anchored Vimshottari sequence."""
    _validate_birth_inputs(local_birth, latitude, longitude)
    if local_birth.tzinfo is None or local_birth.utcoffset() is None:
        # Direct library callers without a zone are interpreted as UTC.
        # User-entered birth times must use the strict API IANA-timezone parser.
        local_birth = local_birth.replace(tzinfo=timezone.utc)
    uses_supplied_ephemeris = tropical_override is not None
    tropical = _validated_position_map(tropical_override) if uses_supplied_ephemeris else tropical_longitudes(local_birth)
    if uses_supplied_ephemeris:
        # The JPL kernel provides planetary positions; lunar nodes use the documented mean-node model.
        rahu, ketu = mean_node_longitudes(local_birth)
        tropical.setdefault("Rahu", rahu)
        tropical.setdefault("Ketu", ketu)
    ayan = ayanamsa_lahiri_approx(local_birth)
    sidereal = {name: norm(value - ayan) for name, value in tropical.items()}
    if ascendant_sidereal_override is not None:
        # Explicit override is already sidereal and takes precedence.
        sidereal["Lagna"] = _validated_longitude(ascendant_sidereal_override)
    else:
        # Reuse the location-aware ascendant from the main D1 chart so that
        # advanced vargas do not silently omit Lagna when no override is given.
        base_chart = calculate_kundli(
            local_birth, latitude, longitude, tropical_override=tropical
        )
        sidereal["Lagna"] = float(base_chart["lagna"]["longitude_degrees"])
    navamsa = {}
    for name, value in sidereal.items():
        position = divisional_position(value, 9, "navamsa")
        navamsa[name] = {
            "rashi": position["rashi"],
            "degree_within_sign": position["degree_within_sign"],
            "division_part": position["division_part"],
            "longitude_degrees": round(norm(value), 4),
            "source_longitude_degrees": round(value, 6),
            "source_nakshatra": nakshatra_name(value),
            "source_nakshatra_pada": nakshatra_pada(value),
        }
    return {
        "birth_datetime_local": local_birth.isoformat(),
        "lagna_sidereal_longitude_degrees": round(sidereal["Lagna"], 4) if "Lagna" in sidereal else None,
        "navamsa_d9": navamsa,
        "divisional_charts": calculate_divisional_charts(sidereal),
        "varga_metadata": {
            "system": "Parashari Shodashvarga mapping conventions",
            "divisions": [1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60],
            "division_names": {"1": "Rashi", **{str(k): v for k, v in VARGA_METHODS.items()}},
            "boundary_policy": "lower_inclusive_upper_exclusive; exact segment boundary enters next segment",
            "d30_method": "unequal_Parashari_trimsamsa_segments",
            "retrograde_status": "not_inferred_without_planetary_velocity_data",
        },
        "planetary_dignities": {
            planet: planetary_dignity(planet, sign_name(value))
            for planet, value in sidereal.items() if planet != "Lagna"
        },
        "natural_relationships": {
            planet: rules for planet, rules in NATURAL_FRIENDSHIPS.items()
            if planet in sidereal
        },
        "relationship_scope": "natural_seven_planet_friendship_only; temporary_relationships_not_calculated",
        "vimshottari": calculate_vimshottari(local_birth, sidereal["Moon"], uses_supplied_ephemeris=uses_supplied_ephemeris),
        "calculation": (
            "advanced_derivations_from_supplied_ephemeris_with_approximate_lahiri"
            if uses_supplied_ephemeris
            else "advanced_derivations_from_low_precision_starter_ephemeris"
        ),
        "accuracy_note_hi": (
            "नवांश और विंशोत्तरी की ग्रह-स्थितियाँ दिए गए ephemeris (जैसे JPL DE440s) से ली गई हैं, "
            "लेकिन लाहिड़ी अयनांश, राहु-केतु पद्धति और वैदिक परंपरा अभी पूर्णतः सत्यापित नहीं हैं। "
            "इसे प्रमाणित भविष्यवाणी या विवाह/स्वास्थ्य/वित्त निर्णय का आधार न मानें।"
            if uses_supplied_ephemeris
            else
            "नवांश और विंशोत्तरी दशा की यह गणना प्रारंभिक निम्न-सटीकता ग्रह-स्थितियों पर आधारित है। "
            "जन्म समय, अयनांश और चन्द्र दीर्घांश की त्रुटि से परिणाम बदल सकते हैं। इसे भविष्यवाणी, "
            "विवाह/स्वास्थ्य/वित्त निर्णय या धार्मिक मुहूर्त के लिए प्रमाणित परिणाम न मानें; "
            "उच्च-सटीकता ephemeris और योग्य ज्योतिषाचार्य से सत्यापन आवश्यक है।"
        ),
    }
