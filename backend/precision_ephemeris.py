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

from vedic_calc import (ayanamsa_lahiri_approx, mean_node_longitudes, mean_obliquity_degrees, norm)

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


def _validate_moment(moment: datetime) -> None:
    """Require a real, timezone-aware datetime within the bundled kernel's range."""
    if not isinstance(moment, datetime):
        raise ValueError("moment must be a datetime instance")
    if moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError("moment must be timezone-aware")
    utc_year = moment.astimezone(timezone.utc).year
    if not EPHEMERIS_START_YEAR <= utc_year <= EPHEMERIS_END_YEAR:
        raise ValueError(
            f"DE440s supports dates in UTC from {EPHEMERIS_START_YEAR} through {EPHEMERIS_END_YEAR}"
        )


def _validate_observer(latitude: float, longitude: float) -> None:
    """Reject booleans, strings, infinities and out-of-range coordinates."""
    from math import isfinite
    if (isinstance(latitude, bool) or not isinstance(latitude, (int, float))
            or not isfinite(latitude) or not -90 <= latitude <= 90):
        raise ValueError("latitude/longitude validation: latitude must be a finite number between -90 and 90")
    if (isinstance(longitude, bool) or not isinstance(longitude, (int, float))
            or not isfinite(longitude) or not -180 <= longitude <= 180):
        raise ValueError("latitude/longitude validation: longitude must be a finite number between -180 and 180")


def _open_kernel(load_file, path: Path, required_targets: tuple[str, ...]):
    """Open a local SPK kernel and fail clearly when required targets are absent."""
    try:
        kernel = load_file(str(path))
    except Exception as exc:
        raise RuntimeError(f"Unable to read local DE440s ephemeris: {exc}") from exc
    missing = []
    for target in required_targets:
        try:
            kernel[target]
        except KeyError:
            missing.append(target)
    if missing:
        close = getattr(kernel, "close", None)
        if callable(close):
            close()
        raise RuntimeError(
            "Ephemeris kernel is missing required target(s): " + ", ".join(missing)
        )
    return kernel


def to_sidereal_longitudes(tropical: dict[str, float], moment: datetime) -> dict[str, float]:
    """Apply the same approximate Lahiri model to validated tropical positions."""
    if not isinstance(tropical, dict) or not tropical:
        raise ValueError("tropical positions must be a non-empty mapping")
    for name, value in tropical.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("planet names must be non-empty strings")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
            raise ValueError(f"{name} longitude must be a finite number")
    missing = {"Sun", "Moon"} - tropical.keys()
    if missing:
        raise ValueError("tropical positions must include Sun and Moon")
    ayanamsa = ayanamsa_lahiri_approx(moment)
    result = {name: norm(value - ayanamsa) for name, value in tropical.items()}
    rahu, ketu = mean_node_longitudes(moment)
    result["Rahu"] = norm(rahu - ayanamsa)
    result["Ketu"] = norm(ketu - ayanamsa)
    return result


def calculate_tropical_longitudes(moment: datetime, ephemeris_path: str | Path) -> dict:
    """Calculate geocentric apparent ecliptic longitudes using a local DE440s file.

    Skyfield is an optional dependency. The ephemeris file is never downloaded
    implicitly by this function; install it explicitly with scripts/download_ephemeris.py.
    """
    _validate_moment(moment)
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

    kernel = _open_kernel(load_file, path, ("earth", *BODY_KEYS.values()))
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


def calculate_sunrise_sunset(moment: datetime, latitude: float, longitude: float,
                             ephemeris_path: str | Path) -> dict[str, str | None]:
    """Find standard apparent sunrise/sunset events for the local civil day.

    Uses Skyfield's solar altitude convention (standard refraction + solar radius,
    approximately -0.833 degrees) with the local DE440s kernel. This is a geometric
    horizon calculation; terrain, buildings and local horizon obstructions are excluded.
    """
    _validate_moment(moment)
    _validate_observer(latitude, longitude)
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

    kernel = _open_kernel(load_file, path, ("earth", "sun"))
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
    _validate_moment(moment)
    if isinstance(max_hours, bool) or not isinstance(max_hours, int) or not 1 <= max_hours <= 96:
        raise ValueError("max_hours must be an integer between 1 and 96")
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
            "nakshatra": int(norm(tropical_moon - ayan) / (360.0 / 27.0)),
            "yoga": int(norm(tropical_sun + tropical_moon - 2.0 * ayan) / (360.0 / 27.0)),
            "karana": min(59, int(separation / 6.0)),
        }

    kernel = _open_kernel(load_file, path, ("earth", "sun", "moon"))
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


def calculate_tropical_ascendant(moment: datetime, latitude: float, longitude: float,
                                 ephemeris_path: str | Path) -> float:
    """Calculate tropical ascendant using Skyfield apparent Greenwich sidereal time.

    The sidereal-time angle is taken from Skyfield's time scale and mean obliquity
    uses the IAU 2006 polynomial. Nutation, true obliquity, topocentric effects,
    and non-whole-sign house systems are not included.
    """
    _validate_moment(moment)
    _validate_observer(latitude, longitude)
    path = Path(ephemeris_path).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"JPL ephemeris file not found: {path}")
    try:
        from skyfield.api import load
    except ImportError as exc:
        raise RuntimeError(
            "Optional astronomy dependencies are missing; install backend/requirements-astronomy.txt"
        ) from exc

    timescale = load.timescale(builtin=True)
    instant = timescale.from_datetime(moment.astimezone(timezone.utc))
    local_sidereal_degrees = norm(float(instant.gast) * 15.0 + longitude)
    obliquity = radians(mean_obliquity_degrees(moment))
    local_sidereal = radians(local_sidereal_degrees)
    geographic_latitude = radians(latitude)
    ascendant = degrees(atan2(
        -cos(local_sidereal),
        sin(local_sidereal) * cos(obliquity)
        + tan(geographic_latitude) * sin(obliquity),
    ))
    return norm(ascendant)
