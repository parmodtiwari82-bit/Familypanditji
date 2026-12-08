"""Advanced Jyotish derivations with explicit provenance and Vedic-convention limits.

Supplied tropical positions (for example, from the JPL DE440s adapter) are used
as-is. Without them, the dependency-free low-precision positions are used.
Both paths still rely on approximate Lahiri ayanamsa and need expert validation.
"""
from __future__ import annotations

from datetime import datetime, timedelta
from math import floor, isfinite, nextafter

from vedic_calc import NAKSHATRAS, norm, nakshatra_name, nakshatra_index, nakshatra_pada, tropical_longitudes, ayanamsa_lahiri_approx, mean_node_longitudes

DASHA_LORDS = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
DASHA_YEARS = {"Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7,
               "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17}
NAKSHATRA_SPAN = 360.0 / 27.0
NAVAMSA_SPAN = 30.0 / 9.0
DASHA_TOTAL = 120.0
YEAR_DAYS = 365.2425


def _validated_longitude(longitude: float) -> float:
    """Normalize a finite numeric longitude; reject booleans and malformed values."""
    if isinstance(longitude, bool) or not isinstance(longitude, (int, float)) or not isfinite(longitude):
        raise ValueError("longitude must be a finite number")
    return norm(float(longitude))


def navamsa_sign(longitude: float) -> str:
    """Return D9 sign using classical movable/fixed/dual sign starting points."""
    from vedic_calc import SIGNS
    value = _validated_longitude(longitude)
    rashi = int(value // 30)
    # Compare against the same representable global boundaries used by the
    # longitude input, rather than adding an epsilon that can move a genuine
    # just-before-boundary value into the next pada.
    navamsa_span = 30.0 / 9.0
    pada = sum(
        1 for part in range(1, 9)
        if value >= rashi * 30.0 + part * navamsa_span
    )
    if rashi % 3 == 0:       # movable: begin from same sign
        start = rashi
    elif rashi % 3 == 1:     # fixed: begin from ninth sign
        start = (rashi + 8) % 12
    else:                   # dual: begin from fifth sign
        start = (rashi + 4) % 12
    return SIGNS[(start + pada) % 12]


def _period_record(lord: str, start: datetime, end: datetime, duration_years: float, birth: datetime) -> dict:
    return {
        "lord": lord,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "duration_years_approx": round(duration_years, 6),
        "active_at_birth": start <= birth < end,
    }


def _subperiods(start: datetime, parent_lord: str, parent_years: float,
                birth: datetime, depth: int) -> list[dict]:
    """Return mathematically proportional Antardasha (depth 1) or Pratyantardasha (depth 2)."""
    first_index = DASHA_LORDS.index(parent_lord)
    cursor = start
    parent_end = start + timedelta(days=parent_years * YEAR_DAYS)
    result = []
    for offset in range(9):
        lord = DASHA_LORDS[(first_index + offset) % 9]
        years = parent_years * DASHA_YEARS[lord] / DASHA_TOTAL
        # Pin the final subperiod to the exact parent endpoint. Repeated
        # floating-point day additions can otherwise accumulate microsecond
        # drift and leave the last child slightly short of its parent.
        end = (parent_end if offset == 8
               else cursor + timedelta(days=years * YEAR_DAYS))
        item = _period_record(lord, cursor, end, years, birth)
        if depth == 1:
            item["pratyantardashas"] = _subperiods(cursor, lord, years, birth, 2)
        result.append(item)
        cursor = end
    return result


def calculate_vimshottari(local_birth: datetime, moon_sidereal_longitude: float) -> dict:
    """Build Mahadasha, Antardasha and Pratyantardasha dates from a validated birth Moon."""
    if not isinstance(local_birth, datetime):
        raise ValueError("local_birth must be a datetime")
    # Legacy callers may supply a naive local wall-clock value. The API layer
    # validates and localizes birth times before calling this calculation.
    if (isinstance(moon_sidereal_longitude, bool)
            or not isinstance(moon_sidereal_longitude, (int, float))
            or not isfinite(moon_sidereal_longitude)):
        raise ValueError("moon_sidereal_longitude must be a finite number")
    moon = norm(float(moon_sidereal_longitude))
    # Use the shared explicit boundary classifier so a genuine longitude
    # immediately before a nakshatra transition is never advanced by epsilon.
    nak_index = nakshatra_index(moon)
    lord_index = nak_index % 9
    # Derive the fractional position from the same boundary-adjusted value
    # used to select nak_index. This avoids undefined Decimal intermediates and
    # keeps exact-boundary classification consistent with the chosen nakshatra.
    # Keep the tiny boundary tolerance out of the elapsed fraction: otherwise
    # an exact-boundary Moon is treated as slightly progressed and shifts the
    # full Mahadasha origin by a few microseconds before birth.
    nakshatra_start = nak_index * 40.0 / 3.0
    nakshatra_end = (nak_index + 1) * 40.0 / 3.0
    nakshatra_width = nakshatra_end - nakshatra_start
    elapsed_within_nakshatra = moon - nakshatra_start
    progress = min(1.0, max(0.0, elapsed_within_nakshatra / nakshatra_width))
    # Adjacent floating-point longitudes can subtract to a value that rounds
    # to the full span. Preserve the strict-before-boundary ordering.
    if moon < nakshatra_end and progress >= 1.0:
        progress = nextafter(1.0, 0.0)
    first_lord = DASHA_LORDS[lord_index]
    first_balance = DASHA_YEARS[first_lord] * (1.0 - progress)
    elapsed_first_years = DASHA_YEARS[first_lord] - first_balance
    first_md_origin = local_birth - timedelta(days=elapsed_first_years * YEAR_DAYS)
    cursor = local_birth
    periods = []
    for offset in range(9):
        lord = DASHA_LORDS[(lord_index + offset) % 9]
        years = first_balance if offset == 0 else float(DASHA_YEARS[lord])
        md_origin = first_md_origin if offset == 0 else cursor
        full_md_end = md_origin + timedelta(days=float(DASHA_YEARS[lord]) * YEAR_DAYS)
        # For the birth Mahadasha, use the same full-period endpoint rather
        # than recomputing it from the remaining balance and accumulating a
        # possible microsecond discrepancy.
        md_end = (full_md_end if offset == 0
                  else cursor + timedelta(days=years * YEAR_DAYS))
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
            "antardashas": _subperiods(md_origin, lord, float(DASHA_YEARS[lord]), local_birth, 1),
        }
        periods.append(period)
        cursor = md_end
    birth_md = next(p for p in periods if datetime.fromisoformat(p["start"]) <= local_birth < datetime.fromisoformat(p["end"]))
    birth_ad = next(a for a in birth_md["antardashas"] if datetime.fromisoformat(a["start"]) <= local_birth < datetime.fromisoformat(a["end"]))
    birth_pd = next(p for p in birth_ad["pratyantardashas"] if datetime.fromisoformat(p["start"]) <= local_birth < datetime.fromisoformat(p["end"]))
    return {
        "system": "Vimshottari Mahadasha / Antardasha / Pratyantardasha",
        "birth_nakshatra": NAKSHATRAS[nak_index],
        "birth_nakshatra_lord": first_lord,
        "nakshatra_progress_fraction": round(progress, 12),
        "mahadasha_periods": periods,
        "birth_period": birth_md["lord"],
        "birth_antardasha": birth_ad["lord"],
        "birth_pratyantardasha": birth_pd["lord"],
        "calculation": "approximate_dates_from_low_precision_moon_longitude",
    }


def divisional_sign(longitude: float, division: int, method: str) -> str:
    """Map a sidereal longitude to a classical varga sign for supported methods."""
    from vedic_calc import SIGNS
    if isinstance(division, bool) or not isinstance(division, int) or division < 1 or division > 60:
        raise ValueError("division must be an integer between 1 and 60")
    value = _validated_longitude(longitude)
    rashi = int(value // 30)
    # Compare against the same representable segment boundaries rather than
    # adding a broad epsilon to the scaled position. A fixed epsilon can move
    # a genuine just-before-boundary longitude into the next varga segment.
    sign_start = rashi * 30.0
    segment_width = 30.0 / division
    part = sum(
        1 for boundary_index in range(1, division)
        if value >= sign_start + boundary_index * segment_width
    )
    part = min(division - 1, part)
    if method == "navamsa":
        return navamsa_sign(value)
    if method == "hora":
        # Parashara Hora: odd signs alternate Leo/Cancer; even signs Cancer/Leo.
        target = (4 if part == 0 else 3) if rashi % 2 == 0 else (3 if part == 0 else 4)
    elif method == "drekkana":
        target = (rashi + (0, 4, 8)[part]) % 12
    elif method == "chaturthamsa":
        # Parashara D4: movable starts from itself, fixed from the 4th,
        # and dual from the 7th sign; each quarter advances by three signs.
        start_offset = (0, 3, 6)[rashi % 3]
        target = (rashi + start_offset + 3 * part) % 12
    elif method == "saptamsa":
        target = (rashi + part) % 12 if rashi % 2 == 0 else (rashi + 6 + part) % 12
    elif method == "dashamsa":
        target = (rashi + part) % 12 if rashi % 2 == 0 else (rashi + 8 + part) % 12
    elif method == "dwadasamsa":
        target = (rashi + part) % 12
    elif method == "shodashamsa":
        # D16: movable signs start from Aries, fixed from Leo, dual from Sagittarius.
        starts = (0, 4, 8)
        target = (starts[rashi % 3] + part) % 12
    elif method == "vimshamsa":
        # D20: movable signs start from Aries, fixed from Sagittarius, dual from Leo.
        starts = (0, 8, 4)
        target = (starts[rashi % 3] + part) % 12
    elif method == "chaturvimshamsa":
        # D24: odd signs start from Leo; even signs start from Cancer.
        target = ((4 if rashi % 2 == 0 else 3) + part) % 12
    elif method == "bhamsa":
        # D27: movable signs start from Aries, fixed from Cancer, dual from Libra.
        starts = (0, 3, 6)
        target = (starts[rashi % 3] + part) % 12
    elif method == "trimsamsa":
        # Parashari unequal 5-part D30 scheme; return the sign owned by the segment lord.
        degree = value % 30
        if rashi % 2 == 0:  # odd rashi (Aries, Gemini, ...)
            segments = ((5, 0), (10, 10), (18, 8), (25, 2), (30, 6))
        else:               # even rashi (Taurus, Cancer, ...)
            segments = ((5, 1), (12, 5), (20, 11), (25, 9), (30, 7))
        target = next(sign for upper, sign in segments if degree < upper)
    elif method == "khavedamsa":
        # D40: odd signs begin from Aries; even signs begin from Libra.
        start = 0 if rashi % 2 == 0 else 6
        target = (start + part) % 12
    elif method == "akshavedamsa":
        # D45: movable signs begin from Aries, fixed from Leo, dual from Sagittarius.
        starts = (0, 4, 8)
        target = (starts[rashi % 3] + part) % 12
    elif method == "shashtiamsa":
        # D60 sign mapping counts each half-degree part forward from the
        # occupied natal sign for both odd and even signs. BPHS reverses the
        # sequence of the sixty amsha names in even signs; that name sequence
        # is distinct from the divisional-sign mapping returned by this API.
        target = (rashi + part) % 12
    else:
        raise ValueError("unsupported varga method")
    return SIGNS[target]


def calculate_divisional_charts(sidereal: dict[str, float]) -> dict:
    """Calculate the 16 classical Shodashavarga sign charts from sidereal longitudes."""
    if not isinstance(sidereal, dict) or not sidereal:
        raise ValueError("sidereal must be a non-empty mapping")
    for body, longitude in sidereal.items():
        if not isinstance(body, str) or not body.strip():
            raise ValueError("sidereal body names must be non-empty strings")
        _validated_longitude(longitude)
    specs = {
        "d2_hora": (2, "hora"),
        "d3_drekkana": (3, "drekkana"),
        "d4_chaturthamsa": (4, "chaturthamsa"),
        "d9_navamsa": (9, "navamsa"),
        "d7_saptamsa": (7, "saptamsa"),
        "d10_dashamsa": (10, "dashamsa"),
        "d12_dwadasamsa": (12, "dwadasamsa"),
        "d16_shodashamsa": (16, "shodashamsa"),
        "d20_vimshamsa": (20, "vimshamsa"),
        "d24_chaturvimshamsa": (24, "chaturvimshamsa"),
        "d27_bhamsa": (27, "bhamsa"),
        "d30_trimsamsa": (30, "trimsamsa"),
        "d40_khavedamsa": (40, "khavedamsa"),
        "d45_akshavedamsa": (45, "akshavedamsa"),
        "d60_shashtiamsa": (60, "shashtiamsa"),
    }
    from vedic_calc import sign_name
    charts = {
        "d1_rashi": {
            planet: {
                "rashi": sign_name(longitude),
                "source_longitude_degrees": round(norm(longitude), 4),
                "nakshatra": nakshatra_name(norm(longitude)),
                "nakshatra_pada": nakshatra_pada(norm(longitude)),
            }
            for planet, longitude in sidereal.items()
        }
    }
    for chart_id, (division, method) in specs.items():
        charts[chart_id] = {
            planet: {
                "rashi": divisional_sign(longitude, division, method),
                "source_longitude_degrees": round(norm(longitude), 4),
                "nakshatra": nakshatra_name(norm(longitude)),
                "nakshatra_pada": nakshatra_pada(norm(longitude)),
            }
            for planet, longitude in sidereal.items()
        }
    return charts


def calculate_advanced_jyotish(local_birth: datetime, latitude: float, longitude: float,
                               tropical_override: dict[str, float] | None = None,
                               ascendant_sidereal_override: float | None = None) -> dict:
    """Return selected varga charts and a birth-anchored Vimshottari sequence.

    Validate the complete input boundary here as this function is also called
    directly by integrations that may bypass the HTTP request schema.
    """
    if not isinstance(local_birth, datetime):
        raise ValueError("local_birth must be a datetime")
    if local_birth.tzinfo is None or local_birth.utcoffset() is None:
        raise ValueError("local_birth must be timezone-aware")
    for label, coordinate, lower, upper in (
        ("latitude", latitude, -90.0, 90.0),
        ("longitude", longitude, -180.0, 180.0),
    ):
        if (isinstance(coordinate, bool) or not isinstance(coordinate, (int, float))
                or not isfinite(coordinate)):
            raise ValueError(f"{label} must be a finite number")
        if not lower <= coordinate <= upper:
            raise ValueError(f"{label} is outside valid range")
    if tropical_override is not None:
        if not isinstance(tropical_override, dict) or not tropical_override:
            raise ValueError("tropical_override must be a non-empty mapping")
        for body, value in tropical_override.items():
            if not isinstance(body, str) or not body.strip():
                raise ValueError("tropical body names must be non-empty strings")
            _validated_longitude(value)
    if ascendant_sidereal_override is not None:
        ascendant_sidereal_override = _validated_longitude(ascendant_sidereal_override)

    uses_supplied_ephemeris = tropical_override is not None
    tropical = dict(tropical_override) if uses_supplied_ephemeris else tropical_longitudes(local_birth)
    if "Moon" not in tropical:
        raise ValueError("tropical positions must include Moon for Vimshottari calculation")
    if uses_supplied_ephemeris and ("Rahu" not in tropical or "Ketu" not in tropical):
        # JPL supplies planetary positions; calculate missing mean lunar nodes only
        # when required. Avoid needless time conversion when both nodes are supplied.
        rahu, ketu = mean_node_longitudes(local_birth)
        tropical.setdefault("Rahu", rahu)
        tropical.setdefault("Ketu", ketu)
    ayan = ayanamsa_lahiri_approx(local_birth)
    sidereal = {name: norm(value - ayan) for name, value in tropical.items()}
    if ascendant_sidereal_override is not None:
        sidereal["Lagna"] = ascendant_sidereal_override
    navamsa = {
        name: {
            "longitude_degrees": round(value, 4),
            "rashi": navamsa_sign(value),
            "nakshatra": nakshatra_name(value),
            "nakshatra_pada": nakshatra_pada(value),
        }
        for name, value in sidereal.items()
    }
    return {
        "birth_datetime_local": local_birth.isoformat(),
        "lagna_sidereal_longitude_degrees": round(sidereal["Lagna"], 4) if "Lagna" in sidereal else None,
        "navamsa_d9": navamsa,
        "divisional_charts": calculate_divisional_charts(sidereal),
        "vimshottari": calculate_vimshottari(local_birth, sidereal["Moon"]),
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
