"""Optional JPL DE440s ephemeris adapter.

This supplies high-precision *tropical geocentric apparent* longitudes for the
Sun, Moon and visible planets. Sidereal conversion still uses the project's
approximate Lahiri ayanamsa; Rahu/Ketu are mean-node approximations. Therefore
this module is an astronomy upgrade component, not a certified Vedic engine.
"""
from __future__ import annotations

from datetime import datetime, timezone, timedelta
from pathlib import Path
from math import atan2, cos, degrees, isfinite, radians, sin, tan

from vedic_calc import ayanamsa_lahiri_approx, jd, norm, nakshatra_index

EPHEMERIS_START_YEAR = 1849
EPHEMERIS_END_YEAR = 2150
BODY_KEYS = {
    "Sun": "sun",
    "Moon": "moon",
    "Mercury": "mercury",
    "Venus": "venus",
    "Mars": "mars barycenter",
    "Jupiter": "jupiter barycenter",
    "Saturn": "saturn barycenter",
}


def mean_node_longitudes(moment: datetime) -> tuple[float, float]:
    """Return approximate mean Rahu and opposite Ketu longitudes."""
    days_since_j2000 = jd(moment) - 2451545.0
    rahu = norm(125.04452 - 0.0529538083 * days_since_j2000)
    return rahu, norm(rahu + 180.0)


def to_sidereal_longitudes(tropical: dict[str, float], moment: datetime) -> dict[str, float]:
    """Apply the existing approximate Lahiri ayanamsa to validated tropical longitudes.

    Reject malformed coordinates rather than allowing NaN/Infinity to silently
    propagate into signs, nakshatras, houses, and divisional charts.
    """
    if moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError("moment must be timezone-aware")
    if not isinstance(tropical, dict) or not tropical:
        raise ValueError("tropical longitudes must be a non-empty mapping")
    for name, value in tropical.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("body names must be non-empty strings")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
            raise ValueError(f"longitude for {name} must be a finite number")
    ayanamsa = ayanamsa_lahiri_approx(moment)
    result = {name: norm(float(value) - ayanamsa) for name, value in tropical.items()}
    rahu, ketu = mean_node_longitudes(moment)
    result["Rahu"] = norm(rahu - ayanamsa)
    result["Ketu"] = norm(ketu - ayanamsa)
    return result


def calculate_tropical_longitudes(moment: datetime, ephemeris_path: str | Path) -> dict:
    """Calculate geocentric apparent ecliptic longitudes using a local DE440s file.

    Skyfield is an optional dependency. The ephemeris file is never downloaded
    implicitly by this function; install it explicitly with scripts/download_ephemeris.py.
    """
    if not isinstance(moment, datetime) or moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError("moment must be a timezone-aware datetime")
    if not EPHEMERIS_START_YEAR <= moment.year <= EPHEMERIS_END_YEAR:
        raise ValueError(
            f"DE440s supports dates from {EPHEMERIS_START_YEAR} through {EPHEMERIS_END_YEAR}"
        )
    path = Path(ephemeris_path).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"JPL ephemeris file not found: {path}")

    try:
        from skyfield.api import load, load_file
        from skyfield.framelib import ecliptic_frame
    except ImportError as exc:
        raise RuntimeError(
            "Optional astronomy dependencies are missing; install backend/requirements-astronomy.txt"
        ) from exc

    kernel = load_file(str(path))
    try:
        timescale = load.timescale(builtin=True)
        instant = timescale.from_datetime(moment.astimezone(timezone.utc))
        earth = kernel["earth"]
        positions = {}
        for display_name, body_name in BODY_KEYS.items():
            apparent = earth.at(instant).observe(kernel[body_name]).apparent()
            _latitude, longitude, _distance = apparent.frame_latlon(ecliptic_frame)
            positions[display_name] = norm(float(longitude.degrees))
        return positions
    finally:
        close = getattr(kernel, "close", None)
        if callable(close):
            close()


def signed_angular_difference(end_degrees: float, start_degrees: float) -> float:
    """Return the shortest signed angular change in degrees in (-180, 180]."""
    if any(isinstance(value, bool) or not isinstance(value, (int, float))
           or not isfinite(value) for value in (end_degrees, start_degrees)):
        raise ValueError("longitudes must be finite numbers")
    return (float(end_degrees) - float(start_degrees) + 180.0) % 360.0 - 180.0


def longitude_motion_state(degrees_per_day: float, stationary_threshold: float = 0.0001) -> str:
    """Classify apparent geocentric longitude motion; this is not a full vakri rule."""
    if (isinstance(degrees_per_day, bool) or not isinstance(degrees_per_day, (int, float))
            or not isfinite(degrees_per_day)):
        raise ValueError("degrees_per_day must be a finite number")
    if (isinstance(stationary_threshold, bool) or not isinstance(stationary_threshold, (int, float))
            or not isfinite(stationary_threshold) or stationary_threshold < 0):
        raise ValueError("stationary_threshold must be a finite non-negative number")
    if degrees_per_day < -stationary_threshold:
        return "retrograde"
    if degrees_per_day > stationary_threshold:
        return "direct"
    return "stationary"


def calculate_tropical_longitude_speeds(moment: datetime, ephemeris_path: str | Path) -> dict[str, float]:
    """Estimate apparent geocentric daily longitude motion from a centered 24-hour interval.

    Positive values are direct, negative values retrograde. Values near zero are
    stationary. This finite-difference estimate is suitable for chart display;
    it does not replace tradition-specific vakri classifications or station-time searches.
    """
    if not isinstance(moment, datetime) or moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError("moment must be a timezone-aware datetime")
    if not EPHEMERIS_START_YEAR <= moment.year <= EPHEMERIS_END_YEAR:
        raise ValueError(
            f"DE440s supports dates from {EPHEMERIS_START_YEAR} through {EPHEMERIS_END_YEAR}"
        )
    path = Path(ephemeris_path).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"JPL ephemeris file not found: {path}")
    try:
        from skyfield.api import load, load_file
        from skyfield.framelib import ecliptic_frame
    except ImportError as exc:
        raise RuntimeError(
            "Optional astronomy dependencies are missing; install backend/requirements-astronomy.txt"
        ) from exc

    kernel = load_file(str(path))
    try:
        timescale = load.timescale(builtin=True)
        utc = moment.astimezone(timezone.utc)
        before = timescale.from_datetime(utc - timedelta(hours=12))
        after = timescale.from_datetime(utc + timedelta(hours=12))
        earth = kernel["earth"]
        speeds = {}
        for display_name, body_name in BODY_KEYS.items():
            body = kernel[body_name]
            before_apparent = earth.at(before).observe(body).apparent()
            after_apparent = earth.at(after).observe(body).apparent()
            _lat0, lon0, _dist0 = before_apparent.frame_latlon(ecliptic_frame)
            _lat1, lon1, _dist1 = after_apparent.frame_latlon(ecliptic_frame)
            change = signed_angular_difference(float(lon1.degrees), float(lon0.degrees))
            speeds[display_name] = change

        # Rahu/Ketu are mean lunar nodes in this engine, not physical DE440s
        # bodies. Derive their matching centered daily rates from the same
        # mean-node model used by the chart positions.
        rahu_before, ketu_before = mean_node_longitudes(utc - timedelta(hours=12))
        rahu_after, ketu_after = mean_node_longitudes(utc + timedelta(hours=12))
        speeds["Rahu"] = signed_angular_difference(rahu_after, rahu_before)
        speeds["Ketu"] = signed_angular_difference(ketu_after, ketu_before)
        return speeds
    finally:
        close = getattr(kernel, "close", None)
        if callable(close):
            close()


def calculate_sunrise_sunset(moment: datetime, latitude: float, longitude: float,
                             ephemeris_path: str | Path) -> dict[str, str | None]:
    """Find standard apparent sunrise/sunset events for the local civil day.

    Uses Skyfield's solar altitude convention (standard refraction + solar radius,
    approximately -0.833 degrees) with the local DE440s kernel. This is a geometric
    horizon calculation; terrain, buildings and local horizon obstructions are excluded.
    """
    if moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError("moment must be timezone-aware")
    for label, coordinate, lower, upper in (
        ("latitude", latitude, -90.0, 90.0),
        ("longitude", longitude, -180.0, 180.0),
    ):
        if (isinstance(coordinate, bool) or not isinstance(coordinate, (int, float))
                or not isfinite(coordinate)):
            raise ValueError(f"{label} must be a finite number")
        if not lower <= coordinate <= upper:
            raise ValueError(f"{label} is outside valid range")
    if not EPHEMERIS_START_YEAR <= moment.year <= EPHEMERIS_END_YEAR:
        raise ValueError(
            f"DE440s supports dates from {EPHEMERIS_START_YEAR} through {EPHEMERIS_END_YEAR}"
        )
    path = Path(ephemeris_path).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"JPL ephemeris file not found: {path}")
    try:
        from skyfield.api import load, load_file, wgs84
        from skyfield import almanac
    except ImportError as exc:
        raise RuntimeError(
            "Optional astronomy dependencies are missing; install backend/requirements-astronomy.txt"
        ) from exc

    kernel = load_file(str(path))
    try:
        timescale = load.timescale(builtin=True)
        observer = wgs84.latlon(latitude_degrees=latitude, longitude_degrees=longitude)
        event_function = almanac.sunrise_sunset(kernel, observer)
        local_start = datetime.combine(moment.date(), datetime.min.time(), tzinfo=moment.tzinfo)
        local_end = local_start + timedelta(days=1)
        t0 = timescale.from_datetime(local_start.astimezone(timezone.utc))
        t1 = timescale.from_datetime(local_end.astimezone(timezone.utc))
        event_times, event_values = almanac.find_discrete(t0, t1, event_function)
        result: dict[str, str | None] = {"sunrise": None, "sunset": None}
        for event_time, is_sun_up in zip(event_times, event_values):
            key = "sunrise" if bool(is_sun_up) else "sunset"
            result[key] = event_time.utc_datetime().astimezone(moment.tzinfo).isoformat()
        return result
    finally:
        close = getattr(kernel, "close", None)
        if callable(close):
            close()


def calculate_panchang_limb_transitions(moment: datetime, ephemeris_path: str | Path,
                                        max_hours: int = 48) -> dict[str, str | None]:
    """Find next Panchang limb boundaries using one local DE440s kernel session.

    Planetary positions come from JPL DE440s. Sidereal nakshatra/yoga boundaries
    still depend on the project's approximate Lahiri ayanamsa; this is not a
    tradition-certified Panchang. A 10-minute scan brackets each boundary and a
    binary search resolves the crossing to about one second.
    """
    if moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError("moment must be timezone-aware")
    if not EPHEMERIS_START_YEAR <= moment.year <= EPHEMERIS_END_YEAR:
        raise ValueError(
            f"DE440s supports dates from {EPHEMERIS_START_YEAR} through {EPHEMERIS_END_YEAR}"
        )
    if not 1 <= max_hours <= 96:
        raise ValueError("max_hours must be between 1 and 96")
    path = Path(ephemeris_path).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"JPL ephemeris file not found: {path}")
    try:
        from skyfield.api import load, load_file
        from skyfield.framelib import ecliptic_frame
    except ImportError as exc:
        raise RuntimeError(
            "Optional astronomy dependencies are missing; install backend/requirements-astronomy.txt"
        ) from exc

    def limb_indices(instant, earth, kernel):
        apparent_sun = earth.at(instant).observe(kernel["sun"]).apparent()
        apparent_moon = earth.at(instant).observe(kernel["moon"]).apparent()
        _sun_lat, sun_lon, _sun_distance = apparent_sun.frame_latlon(ecliptic_frame)
        _moon_lat, moon_lon, _moon_distance = apparent_moon.frame_latlon(ecliptic_frame)
        tropical_sun = norm(float(sun_lon.degrees))
        tropical_moon = norm(float(moon_lon.degrees))
        local_dt = instant.utc_datetime().astimezone(moment.tzinfo)
        ayan = ayanamsa_lahiri_approx(local_dt)
        separation = norm(tropical_moon - tropical_sun)
        return {
            "tithi": min(29, int(separation / 12.0)),
            "nakshatra": nakshatra_index(norm(tropical_moon - ayan)),
            "yoga": nakshatra_index(norm(tropical_sun + tropical_moon - 2.0 * ayan)),
            "karana": min(59, int(separation / 6.0)),
        }

    kernel = load_file(str(path))
    try:
        timescale = load.timescale(builtin=True)
        earth = kernel["earth"]
        start_utc = moment.astimezone(timezone.utc)
        end_utc = start_utc + timedelta(hours=max_hours)
        start_t = timescale.from_datetime(start_utc)
        end_t = timescale.from_datetime(end_utc)
        initial = limb_indices(start_t, earth, kernel)
        found: dict[str, datetime] = {}
        previous_dt = start_utc
        previous_t = start_t
        step = timedelta(minutes=10)
        probe_dt = previous_dt + step
        while probe_dt <= end_utc and len(found) < 4:
            probe_t = timescale.from_datetime(probe_dt)
            indices = limb_indices(probe_t, earth, kernel)
            for limb in ("tithi", "nakshatra", "yoga", "karana"):
                if limb in found or indices[limb] == initial[limb]:
                    continue
                left_dt, right_dt = previous_dt, probe_dt
                left_t = previous_t
                while (right_dt - left_dt).total_seconds() > 1:
                    middle_dt = left_dt + (right_dt - left_dt) / 2
                    middle_t = timescale.from_datetime(middle_dt)
                    if limb_indices(middle_t, earth, kernel)[limb] == initial[limb]:
                        left_dt, left_t = middle_dt, middle_t
                    else:
                        right_dt = middle_dt
                found[limb] = right_dt.astimezone(moment.tzinfo)
            previous_dt, previous_t = probe_dt, probe_t
            probe_dt += step
        return {limb: found[limb].isoformat() if limb in found else None
                for limb in ("tithi", "nakshatra", "yoga", "karana")}
    finally:
        close = getattr(kernel, "close", None)
        if callable(close):
            close()


def ascendant_from_local_sidereal_time(local_sidereal_degrees: float,
                                         latitude: float,
                                         obliquity_degrees: float) -> float:
    """Convert local apparent sidereal time and geographic latitude to tropical ascendant.

    Inputs are degrees. This isolates the spherical astronomy transform so its
    angular and coordinate invariants can be tested without loading an ephemeris.
    """
    for label, value, lower, upper in (
        ("local sidereal angle", local_sidereal_degrees, -1e300, 1e300),
        ("latitude", latitude, -90.0, 90.0),
        ("obliquity", obliquity_degrees, 0.0, 90.0),
    ):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
            raise ValueError(f"{label} must be a finite number")
        if not lower <= value <= upper:
            raise ValueError(f"{label} is outside valid range")
    if abs(float(latitude)) == 90.0:
        raise ValueError("latitude at either geographic pole has no conventional ascendant")
    theta = radians(norm(float(local_sidereal_degrees)))
    phi = radians(float(latitude))
    epsilon = radians(float(obliquity_degrees))
    # atan2 above identifies the descending horizon intersection. The
    # ascendant is the opposite (east/rising) intersection, 180 degrees away.
    result = norm(degrees(atan2(
        -cos(theta), sin(theta) * cos(epsilon) + tan(phi) * sin(epsilon)
    )) + 180.0)
    # Floating-point modulo can round a tiny negative angle to exactly 360.0.
    # Keep the public longitude in the canonical half-open interval [0, 360).
    return 0.0 if result >= 360.0 else result


def calculate_tropical_ascendant(moment: datetime, latitude: float, longitude: float,
                                 ephemeris_path: str | Path) -> float:
    """Calculate tropical ascendant using Skyfield apparent Greenwich sidereal time.

    The sidereal-time angle is taken from Skyfield's time scale. Obliquity of date
    still uses the project's compact polynomial approximation, so this is an
    improved ascendant input, not a certified high-precision house calculation.
    """
    if not isinstance(moment, datetime) or moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError("moment must be timezone-aware")
    for label, coordinate, lower, upper in (
        ("latitude", latitude, -90.0, 90.0),
        ("longitude", longitude, -180.0, 180.0),
    ):
        if (isinstance(coordinate, bool) or not isinstance(coordinate, (int, float))
                or not isfinite(coordinate)):
            raise ValueError(f"{label} must be a finite number")
        if not lower <= coordinate <= upper:
            raise ValueError(f"{label} is outside valid range")
    if abs(float(latitude)) == 90.0:
        raise ValueError("latitude at either geographic pole has no conventional ascendant")
    if not EPHEMERIS_START_YEAR <= moment.year <= EPHEMERIS_END_YEAR:
        raise ValueError(
            f"DE440s supports dates from {EPHEMERIS_START_YEAR} through {EPHEMERIS_END_YEAR}"
        )
    path = Path(ephemeris_path).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"JPL ephemeris file not found: {path}")
    try:
        from skyfield.api import load, load_file
    except ImportError as exc:
        raise RuntimeError(
            "Optional astronomy dependencies are missing; install backend/requirements-astronomy.txt"
        ) from exc

    kernel = load_file(str(path))
    try:
        timescale = load.timescale(builtin=True)
        instant = timescale.from_datetime(moment.astimezone(timezone.utc))
        local_sidereal_degrees = norm(float(instant.gast) * 15.0 + longitude)
        centuries = (jd(moment) - 2451545.0) / 36525.0
        obliquity = radians(23.439291 - 0.0130042 * centuries)
        return ascendant_from_local_sidereal_time(
            local_sidereal_degrees, latitude, degrees(obliquity)
        )
    finally:
        close = getattr(kernel, "close", None)
        if callable(close):
            close()


def midheaven_from_local_sidereal_time(local_sidereal_degrees: float,
                                        obliquity_degrees: float) -> float:
    """Return tropical ecliptic longitude of the upper meridian (Midheaven).

    The formula is the ecliptic/equatorial coordinate transform of the local
    meridian. Inputs are local apparent sidereal angle and true obliquity,
    both in degrees.
    """
    for label, value, lower, upper in (
        ("local sidereal angle", local_sidereal_degrees, -1e300, 1e300),
        ("obliquity", obliquity_degrees, 0.0, 90.0),
    ):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
            raise ValueError(f"{label} must be a finite number")
        if not lower <= value <= upper:
            raise ValueError(f"{label} is outside valid range")
    theta = radians(norm(float(local_sidereal_degrees)))
    epsilon = radians(float(obliquity_degrees))
    result = norm(degrees(atan2(sin(theta), cos(theta) * cos(epsilon))))
    return 0.0 if result >= 360.0 else result
