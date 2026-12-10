"""Free, dependency-free approximate Vedic calendar and chart calculations.

Uses published low-precision orbital-element approximations (not a Swiss Ephemeris
replacement). Output is explicitly marked approximate and must be cross-checked
against a trusted regional Panchang/Acharya before ritual or life decisions.
"""
from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from math import atan, atan2, cos, degrees, floor, isfinite, radians, sin, sqrt, tan
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

SIGNS = ["मेष", "वृषभ", "मिथुन", "कर्क", "सिंह", "कन्या", "तुला", "वृश्चिक", "धनु", "मकर", "कुम्भ", "मीन"]
NAKSHATRAS = ["अश्विनी","भरणी","कृत्तिका","रोहिणी","मृगशिरा","आर्द्रा","पुनर्वसु","पुष्य","आश्लेषा","मघा","पूर्वा फाल्गुनी","उत्तरा फाल्गुनी","हस्त","चित्रा","स्वाती","विशाखा","अनुराधा","ज्येष्ठा","मूल","पूर्वाषाढ़ा","उत्तराषाढ़ा","श्रवण","धनिष्ठा","शतभिषा","पूर्वा भाद्रपद","उत्तरा भाद्रपद","रेवती"]
TITHIS = ["शुक्ल प्रतिपदा","शुक्ल द्वितीया","शुक्ल तृतीया","शुक्ल चतुर्थी","शुक्ल पंचमी","शुक्ल षष्ठी","शुक्ल सप्तमी","शुक्ल अष्टमी","शुक्ल नवमी","शुक्ल दशमी","शुक्ल एकादशी","शुक्ल द्वादशी","शुक्ल त्रयोदशी","शुक्ल चतुर्दशी","पूर्णिमा","कृष्ण प्रतिपदा","कृष्ण द्वितीया","कृष्ण तृतीया","कृष्ण चतुर्थी","कृष्ण पंचमी","कृष्ण षष्ठी","कृष्ण सप्तमी","कृष्ण अष्टमी","कृष्ण नवमी","कृष्ण दशमी","कृष्ण एकादशी","कृष्ण द्वादशी","कृष्ण त्रयोदशी","कृष्ण चतुर्दशी","अमावस्या"]
YOGAS = ["विष्कम्भ","प्रीति","आयुष्मान","सौभाग्य","शोभन","अतिगण्ड","सुकर्मा","धृति","शूल","गण्ड","वृद्धि","ध्रुव","व्याघात","हर्षण","वज्र","सिद्धि","व्यतीपात","वरीयान","परिघ","शिव","सिद्ध","साध्य","शुभ","शुक्ल","ब्रह्म","इन्द्र","वैधृति"]
KARANAS = ["बव","बालव","कौलव","तैतिल","गर","वणिज","विष्टि","शकुनि","चतुष्पद","नाग","किंस्तुघ्न"]
PLANET_ELEMENTS = {
    "Mercury": (48.3313, 3.24587e-5, 7.0047, 5.00e-8, 29.1241, 1.01444e-5, .387098, 0, .205635, 5.59e-10, 168.6562, 4.0923344368),
    "Venus": (76.6799, 2.46590e-5, 3.3946, 2.75e-8, 54.8910, 1.38374e-5, .723330, 0, .006773, -1.302e-9, 48.0052, 1.6021302244),
    "Earth": (0, 0, 0, 0, 282.9404, 4.70935e-5, 1.0, 0, .016709, -1.151e-9, 356.0470, .9856002585),
    "Mars": (49.5574, 2.11081e-5, 1.8497, -1.78e-8, 286.5016, 2.92961e-5, 1.523688, 0, .093405, 2.516e-9, 18.6021, .5240207766),
    "Jupiter": (100.4542, 2.76854e-5, 1.3030, -1.557e-7, 273.8777, 1.64505e-5, 5.20256, 0, .048498, 4.469e-9, 19.8950, .0830853001),
    "Saturn": (113.6634, 2.38980e-5, 2.4886, -1.081e-7, 339.3939, 2.97661e-5, 9.55475, 0, .055546, -9.499e-9, 316.9670, .0334442282),
}
def norm(x: float) -> float:
    return x % 360.0


def _validate_calculation_inputs(local_dt: datetime, latitude: float, longitude: float,
                                 tropical_override: dict[str, float] | None = None) -> dict[str, float] | None:
    """Validate common inputs before any chart or Panchang arithmetic."""
    if not isinstance(local_dt, datetime):
        raise ValueError("birth datetime must be a datetime instance")
    if local_dt.tzinfo is None or local_dt.utcoffset() is None:
        raise ValueError("birth datetime must include a valid timezone")
    if (isinstance(latitude, bool) or not isinstance(latitude, (int, float))
            or not isfinite(latitude) or not -90 <= latitude <= 90):
        raise ValueError("latitude must be a finite number between -90 and 90")
    if (isinstance(longitude, bool) or not isinstance(longitude, (int, float))
            or not isfinite(longitude) or not -180 <= longitude <= 180):
        raise ValueError("longitude must be a finite number between -180 and 180")
    if tropical_override is None:
        return None
    if not isinstance(tropical_override, dict) or not tropical_override:
        raise ValueError("tropical positions must be a non-empty mapping")
    clean: dict[str, float] = {}
    for name, value in tropical_override.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("planet names must be non-empty strings")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
            raise ValueError(f"{name} longitude must be a finite number")
        clean[name] = norm(float(value))
    missing = {"Sun", "Moon"} - clean.keys()
    if missing:
        raise ValueError("tropical positions must include Sun and Moon")
    return clean

def jd(dt: datetime) -> float:
    """Convert an aware datetime to Julian Date using UTC calendar arithmetic.

    Avoids platform timestamp limits and makes the UTC conversion explicit.
    Naive datetimes are retained as legacy-compatible inputs interpreted by
    Python's local-time rules; public birth-time parsing always returns aware
    datetimes and must be used for user-entered birth data.
    """
    utc = dt.astimezone(timezone.utc)
    fraction = (
        utc.hour * 3600 + utc.minute * 60 + utc.second
        + utc.microsecond / 1_000_000
    ) / 86400.0
    return utc.date().toordinal() + 1721424.5 + fraction

def kepler_position(name: str, d: float) -> tuple[float, float, float]:
    N0, Nd, i0, id_, w0, wd, a0, ad, e0, ed, M0, Md = PLANET_ELEMENTS[name]
    N, inc, w = radians(N0 + Nd*d), radians(i0 + id_*d), radians(w0 + wd*d)
    a, e, M = a0 + ad*d, e0 + ed*d, radians(norm(M0 + Md*d))
    E = M + e*sin(M)*(1 + e*cos(M))
    for _ in range(8):
        E -= (E - e*sin(E) - M) / (1 - e*cos(E))
    xv, yv = a*(cos(E)-e), a*sqrt(1-e*e)*sin(E)
    v = atan2(yv, xv)
    r = sqrt(xv*xv + yv*yv)
    x = r*(cos(N)*cos(v+w)-sin(N)*sin(v+w)*cos(inc))
    y = r*(sin(N)*cos(v+w)+cos(N)*sin(v+w)*cos(inc))
    z = r*sin(v+w)*sin(inc)
    return x, y, z

def moon_longitude(d: float) -> float:
    N = radians(norm(125.1228 - .0529538083*d))
    inc = radians(5.1454)
    w = radians(norm(318.0634 + .1643573223*d))
    a, e = 60.2666, .0549
    M = radians(norm(115.3654 + 13.0649929509*d))
    E = M + e*sin(M)*(1+e*cos(M))
    for _ in range(8):
        E -= (E-e*sin(E)-M)/(1-e*cos(E))
    xv, yv = a*(cos(E)-e), a*sqrt(1-e*e)*sin(E)
    v, r = atan2(yv,xv), sqrt(xv*xv+yv*yv)
    x = r*(cos(N)*cos(v+w)-sin(N)*sin(v+w)*cos(inc))
    y = r*(sin(N)*cos(v+w)+cos(N)*sin(v+w)*cos(inc))
    lon = norm(degrees(atan2(y,x)))
    # Main lunar longitude perturbations (degrees).
    Ms = radians(norm(356.0470 + .9856002585*d))
    Lm = radians(norm(13.1763966*d + 218.316))
    D = radians(norm(297.8501921 + 12.19074912*d))
    F = radians(norm(93.2720950 + 13.22935024*d))
    lon += (-1.274*sin(M-2*D) + .658*sin(2*D) - .186*sin(Ms)
            - .059*sin(2*M-2*D) - .057*sin(M-2*D+Ms)
            + .053*sin(M+2*D) + .046*sin(2*D-Ms)
            + .041*sin(M-Ms) - .035*sin(D) - .031*sin(M+Ms)
            - .015*sin(2*F-2*D) + .011*sin(M-4*D))
    return norm(lon)

def tropical_longitudes(dt: datetime) -> dict[str, float]:
    d = jd(dt) - 2451543.5
    earth = kepler_position("Earth", d)
    result = {}
    for planet in ("Mercury","Venus","Mars","Jupiter","Saturn"):
        p = kepler_position(planet,d)
        result[planet] = norm(degrees(atan2(p[1]-earth[1],p[0]-earth[0])))
    result["Sun"] = norm(degrees(atan2(-earth[1],-earth[0])))
    result["Moon"] = moon_longitude(d)
    # Use the same J2000 epoch and UTC-normalized node model as the JPL adapter.
    # The previous expression used d from JD 2451543.5 with a J2000 constant,
    # shifting the node by about 0.08 degrees.
    result["Rahu"], result["Ketu"] = mean_node_longitudes(dt)
    return result

MEAN_NODE_MODEL_ID = "linear_mean_lunar_node_j2000"
MEAN_NODE_REFERENCE_JD = 2451545.0
MEAN_NODE_REFERENCE_LONGITUDE_DEGREES = 125.04452
MEAN_NODE_DAILY_RATE_DEGREES = -0.0529538083


def mean_node_longitudes(dt: datetime) -> tuple[float, float]:
    """Return mean tropical Rahu/Ketu longitudes from a linear J2000 model."""
    days_since_j2000 = jd(dt) - MEAN_NODE_REFERENCE_JD
    rahu = norm(
        MEAN_NODE_REFERENCE_LONGITUDE_DEGREES
        + MEAN_NODE_DAILY_RATE_DEGREES * days_since_j2000
    )
    return rahu, norm(rahu + 180.0)


def mean_node_metadata() -> dict:
    """Machine-readable node convention and approximation parameters."""
    return {
        "model_id": MEAN_NODE_MODEL_ID,
        "status": "mean_node_approximation",
        "reference_epoch": "J2000.0",
        "reference_julian_date": MEAN_NODE_REFERENCE_JD,
        "rahu_reference_longitude_degrees": MEAN_NODE_REFERENCE_LONGITUDE_DEGREES,
        "rahu_rate_degrees_per_day": MEAN_NODE_DAILY_RATE_DEGREES,
        "ketu_convention": "exactly_180_degrees_opposite_rahu",
        "true_node": False,
    }


# Explicitly named approximation: linearized Lahiri-like model, not a
# standards-grade implementation of the Lahiri/Chitrapaksha ayanamsa.
AYANAMSA_MODEL_ID = "lahiri_linear_approx_j2000"
AYANAMSA_REFERENCE_JD = 2451545.0
AYANAMSA_REFERENCE_DEGREES = 23.85675
AYANAMSA_PRECESSION_ARCSECONDS_PER_YEAR = 50.290966
SIDEREAL_YEAR_DAYS = 365.2425


def ayanamsa_lahiri_approx(dt: datetime) -> float:
    """Return the project's linear Lahiri-like approximation in degrees.

    The model is anchored at J2000.0 and advances at a fixed 50.290966
    arcseconds/year. It is intentionally labeled approximate; it does not
    implement nutation, a full precession model, or an authoritative Lahiri
    realization for historical/future epochs.
    """
    years = (jd(dt) - AYANAMSA_REFERENCE_JD) / SIDEREAL_YEAR_DAYS
    return AYANAMSA_REFERENCE_DEGREES + years * (
        AYANAMSA_PRECESSION_ARCSECONDS_PER_YEAR / 3600.0
    )


def ayanamsa_metadata() -> dict:
    """Machine-readable provenance and limitations for sidereal conversion."""
    return {
        "model_id": AYANAMSA_MODEL_ID,
        "name": "Linear Lahiri-like approximation",
        "status": "approximate_not_authoritative_lahiri",
        "reference_epoch": "J2000.0",
        "reference_julian_date": AYANAMSA_REFERENCE_JD,
        "reference_value_degrees": AYANAMSA_REFERENCE_DEGREES,
        "fixed_rate_arcseconds_per_year": AYANAMSA_PRECESSION_ARCSECONDS_PER_YEAR,
        "year_length_days": SIDEREAL_YEAR_DAYS,
        "limitations": [
            "linear fixed-rate approximation",
            "no nutation model",
            "not independently calibrated against an authoritative Lahiri implementation",
        ],
    }


def mean_obliquity_degrees(moment: datetime) -> float:
    """IAU 2006 polynomial mean obliquity of the ecliptic, in degrees.

    This is mean obliquity only; it does not add nutation to obtain true
    obliquity. The polynomial is evaluated in Julian centuries from J2000.0.
    """
    centuries = (jd(moment) - 2451545.0) / 36525.0
    arcseconds = (
        84381.406
        - 46.836769 * centuries
        - 0.0001831 * centuries**2
        + 0.00200340 * centuries**3
        - 0.000000576 * centuries**4
        - 0.0000000434 * centuries**5
    )
    return arcseconds / 3600.0

def sign_name(lon: float) -> str:
    return SIGNS[int(norm(lon)//30)]

def nakshatra_name(lon: float) -> str:
    return NAKSHATRAS[int(norm(lon)/(360/27))]


def nakshatra_pada(lon: float) -> int:
    """Return the 1–4 pada number within the longitude's nakshatra."""
    value = norm(lon)
    return min(4, int((value % (360.0 / 27.0)) / (360.0 / 108.0)) + 1)

def solar_event(day: date, latitude: float, longitude: float, sunrise: bool) -> str | None:
    """Return a NOAA-approximate sunrise/sunset instant as an ISO UTC timestamp."""
    if not isinstance(day, date) or isinstance(day, datetime):
        raise ValueError("day must be a calendar date")
    if (isinstance(latitude, bool) or not isinstance(latitude, (int, float))
            or not isfinite(latitude) or not -90 <= latitude <= 90):
        raise ValueError("latitude must be a finite number between -90 and 90")
    if (isinstance(longitude, bool) or not isinstance(longitude, (int, float))
            or not isfinite(longitude) or not -180 <= longitude <= 180):
        raise ValueError("longitude must be a finite number between -180 and 180")
    if not isinstance(sunrise, bool):
        raise ValueError("sunrise must be a boolean")
    n = day.timetuple().tm_yday
    lng_hour = longitude / 15
    t = n + ((6 if sunrise else 18) - lng_hour)/24
    M = .9856*t - 3.289
    L = norm(M + 1.916*sin(radians(M)) + .020*sin(2*radians(M)) + 282.634)
    RA = norm(degrees(atan(.91764*tan(radians(L)))))
    RA += floor(L/90)*90 - floor(RA/90)*90
    RA /= 15
    sin_dec = .39782*sin(radians(L))
    cos_dec = cos(asin_safe(sin_dec))
    cos_h = (cos(radians(90.833)) - sin_dec*sin(radians(latitude)))/(cos_dec*cos(radians(latitude)))
    if cos_h > 1 or cos_h < -1:
        return None
    H = (360-degrees(acos_safe(cos_h)) if sunrise else degrees(acos_safe(cos_h)))/15
    T = H + RA - .06571*t - 6.622
    # Normalize the local-solar event hour, not UTC hours. This preserves
    # the correct UTC date on both sides of the date line (Tokyo sunrise can
    # be on the previous UTC date; Honolulu sunset can be on the next one).
    T %= 24
    utc_hours = T - lng_hour
    utc_midnight = datetime.combine(day, time.min, tzinfo=timezone.utc)
    return (utc_midnight + timedelta(hours=utc_hours)).isoformat()

def asin_safe(x: float) -> float:
    from math import asin
    return asin(max(-1,min(1,x)))

def acos_safe(x: float) -> float:
    from math import acos
    return acos(max(-1,min(1,x)))

def _panchang_indices(moment: datetime, tropical_override: dict[str, float] | None = None) -> dict[str, int]:
    """Return the four moving Panchang limb indices at a timezone-aware instant."""
    longs = tropical_override or tropical_longitudes(moment)
    ayan = ayanamsa_lahiri_approx(moment)
    moon_sun = norm(longs["Moon"] - longs["Sun"])
    return {
        "tithi": min(29, int(moon_sun / 12.0)),
        "nakshatra": int(norm(longs["Moon"] - ayan) / (360.0 / 27.0)),
        "yoga": int(norm(longs["Sun"] + longs["Moon"] - 2.0 * ayan) / (360.0 / 27.0)),
        "karana": min(59, int(moon_sun / 6.0)),
    }


def _next_limb_transition(local_dt: datetime, limb: str) -> str | None:
    """Find the next approximate limb boundary using UTC scan and binary search.

    UTC stepping prevents DST gaps/folds from distorting elapsed time. The
    result is converted back to the original local timezone for presentation.
    """
    zone = local_dt.tzinfo
    start_utc = local_dt.astimezone(timezone.utc)
    initial = _panchang_indices(local_dt)[limb]
    left = start_utc
    right = start_utc + timedelta(hours=48)
    step = timedelta(minutes=10)
    probe = left + step
    found = None
    while probe <= right:
        local_probe = probe.astimezone(zone)
        if _panchang_indices(local_probe)[limb] != initial:
            found = probe
            break
        left = probe
        probe += step
    if found is None:
        return None
    right = found
    # Resolve the bracket to approximately one elapsed second.
    while (right - left).total_seconds() > 1:
        middle = left + (right - left) / 2
        if _panchang_indices(middle.astimezone(zone))[limb] == initial:
            left = middle
        else:
            right = middle
    return right.astimezone(zone).isoformat()


def calculate_panchang(local_dt: datetime, latitude: float, longitude: float,
                       tropical_override: dict[str, float] | None = None) -> dict:
    validated = _validate_calculation_inputs(local_dt, latitude, longitude, tropical_override)
    longs = validated if validated is not None else tropical_longitudes(local_dt)
    moon_sun = norm(longs["Moon"]-longs["Sun"])
    tithi_index = min(29, int(moon_sun/12))
    yoga_index = int(norm(longs["Sun"]+longs["Moon"]-2*ayanamsa_lahiri_approx(local_dt))/(360/27))
    karana_index = int(moon_sun/6)
    if karana_index == 0:
        karana = "किंस्तुघ्न"
    elif karana_index >= 57:
        karana = ["शकुनि", "चतुष्पद", "नाग"][karana_index-57]
    else:
        karana = ["बव","बालव","कौलव","तैतिल","गर","वणिज","विष्टि"][(karana_index-1)%7]
    weekday = ["सोमवार","मंगलवार","बुधवार","गुरुवार","शुक्रवार","शनिवार","रविवार"][local_dt.weekday()]
    sunrise_utc = solar_event(local_dt.date(),latitude,longitude,True)
    sunset_utc = solar_event(local_dt.date(),latitude,longitude,False)
    tz = local_dt.tzinfo
    return {
        "date": local_dt.date().isoformat(), "weekday": weekday, "vara": weekday,
        "tithi": TITHIS[tithi_index], "tithi_number": tithi_index+1,
        "nakshatra": nakshatra_name(norm(longs["Moon"]-ayanamsa_lahiri_approx(local_dt))),
        "yoga": YOGAS[yoga_index], "karana": karana,
        "panchang_limbs": {
            "tithi": TITHIS[tithi_index],
            "vara": weekday,
            "nakshatra": nakshatra_name(norm(longs["Moon"]-ayanamsa_lahiri_approx(local_dt))),
            "yoga": YOGAS[yoga_index],
            "karana": karana,
        },
        "moon_sign": sign_name(norm(longs["Moon"]-ayanamsa_lahiri_approx(local_dt))),
        "sun_sign": sign_name(norm(longs["Sun"]-ayanamsa_lahiri_approx(local_dt))),
        "sunrise": datetime.fromisoformat(sunrise_utc).astimezone(tz).isoformat() if sunrise_utc else None,
        "sunset": datetime.fromisoformat(sunset_utc).astimezone(tz).isoformat() if sunset_utc else None,
        "limb_ends_at": ({
            "tithi": _next_limb_transition(local_dt, "tithi"),
            "nakshatra": _next_limb_transition(local_dt, "nakshatra"),
            "yoga": _next_limb_transition(local_dt, "yoga"),
            "karana": _next_limb_transition(local_dt, "karana"),
        } if tropical_override is None else None),
        "transition_times_status": ("estimated_low_precision" if tropical_override is None else "not_calculated_for_jpl_mode"),
        "ayanamsa_model": ayanamsa_metadata(),
        "node_model": mean_node_metadata(),
        "birth_datetime_utc": local_dt.astimezone(timezone.utc).isoformat(),
        "coordinate_reference": "WGS84_geodetic_latitude_longitude",
        "calculation": ("free_low_precision_astronomical_approximation" if tropical_override is None else "jpl_de440s_planetary_positions_with_approximate_vedic_conventions"),
        "accuracy_note_hi": "यह निःशुल्क प्रारंभिक खगोलीय गणना है। स्थानीय पंचांग, अयनांश, दृश्य क्षितिज और परंपरा के अनुसार अंतर हो सकता है। पूजा/व्रत के अंतिम निर्णय से पहले स्थानीय प्रमाणित पंचांग/आचार्य से मिलान करें।",
    }


def calculate_panchang_day(local_date: date, timezone_name: str, latitude: float,
                           longitude: float,
                           tropical_override: dict[str, float] | None = None,
                           sunrise_local_override: str | None = None,
                           use_provided_sunrise: bool = False) -> dict:
    """Calculate the daily Panchang at local sunrise, falling back to local noon at polar dates."""
    if not isinstance(local_date, date) or isinstance(local_date, datetime):
        raise ValueError("local_date must be a calendar date")
    # Local noon is an unambiguous anchor used to resolve the requested IANA zone.
    local_noon = parse_local_datetime(local_date.isoformat(), "12:00", timezone_name)
    if use_provided_sunrise:
        if sunrise_local_override is None:
            reference = local_noon
            boundary_status = "provided_ephemeris_no_sunrise_local_noon_fallback"
        else:
            if not isinstance(sunrise_local_override, str) or not sunrise_local_override.strip():
                raise ValueError("sunrise_local_override must be a non-empty ISO datetime")
            try:
                sunrise = datetime.fromisoformat(sunrise_local_override)
            except ValueError as exc:
                raise ValueError("sunrise_local_override must be a valid ISO datetime") from exc
            if sunrise.tzinfo is None or sunrise.utcoffset() is None:
                raise ValueError("sunrise_local_override must include a timezone")
            sunrise = sunrise.astimezone(local_noon.tzinfo)
            if sunrise.date() != local_date:
                raise ValueError("sunrise_local_override must fall on the requested local date")
            reference = sunrise
            boundary_status = "provided_ephemeris_local_sunrise"
    else:
        sunrise_utc = solar_event(local_date, latitude, longitude, True)
        if sunrise_utc is None:
            reference = local_noon
            boundary_status = "no_sunrise_local_noon_fallback"
        else:
            reference = datetime.fromisoformat(sunrise_utc).astimezone(local_noon.tzinfo)
            boundary_status = "noaa_approximate_local_sunrise"
    result = calculate_panchang(reference, latitude, longitude, tropical_override)
    result["date"] = local_date.isoformat()
    result["panchang_day_date"] = local_date.isoformat()
    result["day_boundary"] = {
        "rule": "local_sunrise",
        "reference_instant": reference.isoformat(),
        "status": boundary_status,
        "fallback": "local_noon_only_when_sunrise_is_unavailable",
    }
    return result


def calculate_kundli(local_dt: datetime, latitude: float, longitude: float,
                     tropical_override: dict[str, float] | None = None,
                     ascendant_tropical_override: float | None = None) -> dict:
    validated = _validate_calculation_inputs(local_dt, latitude, longitude, tropical_override)
    longs = validated if validated is not None else tropical_longitudes(local_dt)
    if ascendant_tropical_override is not None:
        if (isinstance(ascendant_tropical_override, bool)
                or not isinstance(ascendant_tropical_override, (int, float))
                or not isfinite(ascendant_tropical_override)):
            raise ValueError("ascendant longitude must be a finite number")
    if tropical_override is not None:
        # DE440s supplies the Sun and planets; Rahu/Ketu are mean-node calculations.
        rahu, ketu = mean_node_longitudes(local_dt)
        longs.setdefault("Rahu", rahu)
        longs.setdefault("Ketu", ketu)
    ayan = ayanamsa_lahiri_approx(local_dt)
    sidereal = {name: norm(value-ayan) for name,value in longs.items()}
    # Approximate local sidereal time and ascendant from ecliptic horizon intersection.
    utc = local_dt.astimezone(timezone.utc)
    T = (jd(utc)-2451545.0)/36525
    gmst = norm(280.46061837 + 360.98564736629*(jd(utc)-2451545.0) + .000387933*T*T - T*T*T/38710000)
    lst = radians(norm(gmst+longitude))
    eps = radians(mean_obliquity_degrees(local_dt))
    lat = radians(latitude)
    asc = (norm(ascendant_tropical_override) if ascendant_tropical_override is not None
           else norm(degrees(atan2(-cos(lst), sin(lst)*cos(eps)+tan(lat)*sin(eps)))))
    asc_sidereal = norm(asc-ayan)
    lagna_sign_index = int(asc_sidereal // 30)
    planets = {}
    houses = [
        {"number": house_number, "rashi": SIGNS[(lagna_sign_index + house_number - 1) % 12], "planets": []}
        for house_number in range(1, 13)
    ]
    for name, value in sidereal.items():
        planet_sign_index = int(norm(value) // 30)
        house_number = ((planet_sign_index - lagna_sign_index) % 12) + 1
        planets[name] = {
            "longitude_degrees": round(value, 6),
            "rashi": sign_name(value),
            "degree_within_sign": round(norm(value) % 30.0, 6),
            "nakshatra": nakshatra_name(value),
            "nakshatra_pada": nakshatra_pada(value),
            "house": house_number,
            "motion_status": "not_calculated_by_current_position_only_ephemeris",
        }
        houses[house_number - 1]["planets"].append(name)
    return {
        "birth_datetime_local": local_dt.isoformat(), "latitude": latitude, "longitude": longitude,
        "ayanamsa": "Lahiri-style approximate", "ayanamsa_degrees": round(ayan,5),
        "ayanamsa_model": ayanamsa_metadata(),
        "node_model": mean_node_metadata(),
        "obliquity_model": {
            "id": "IAU_2006_mean_obliquity_polynomial",
            "status": "mean_obliquity_nutation_not_included",
            "units": "degrees",
        },
        "birth_datetime_utc": local_dt.astimezone(timezone.utc).isoformat(),
        "coordinate_reference": "WGS84_geodetic_latitude_longitude",
        "lagna": {
            "longitude_degrees": round(asc_sidereal, 6),
            "rashi": sign_name(asc_sidereal),
            "degree_within_sign": round(norm(asc_sidereal) % 30.0, 6),
            "nakshatra": nakshatra_name(asc_sidereal),
            "nakshatra_pada": nakshatra_pada(asc_sidereal),
        },
        "planets": planets,
        "houses": houses,
        "house_system": ("whole_sign_from_skyfield_GAST_and_IAU2006_mean_obliquity" if ascendant_tropical_override is not None else "whole_sign_from_approximate_GMST_and_IAU2006_mean_obliquity_ascendant"),
        "ascendant_calculation": ("Skyfield_apparent_GAST_plus_IAU2006_mean_obliquity" if ascendant_tropical_override is not None else "approximate_GMST_plus_IAU2006_mean_obliquity"),
        "calculation": ("JPL_DE440s_planetary_positions_with_Skyfield_sidereal_time_and_approximate_Vedic_conventions" if tropical_override is not None else "free_low_precision_orbital_approximation"),
        "accuracy_note_hi": ("ग्रहों की स्थिति JPL DE440s और लग्न का GAST Skyfield से लिया गया है; अयनांश अनुमानित है तथा mean obliquity में nutation शामिल नहीं है। जन्म समय में कुछ मिनट का अंतर लग्न बदल सकता है। इसे प्रमाणित कुंडली न मानें; योग्य ज्योतिषाचार्य से सत्यापन आवश्यक है।" if tropical_override is not None else "यह निःशुल्क प्रारंभिक जन्मकुंडली गणना निम्न-सटीकता अनुमान पर आधारित है; प्रमाणित ज्योतिषीय पंचांग/Swiss Ephemeris स्तर की सटीकता का दावा नहीं। लग्न में IAU 2006 mean obliquity और अनुमानित GMST उपयोग होता है; nutation शामिल नहीं है। जन्म समय में कुछ मिनट का अंतर लग्न बदल सकता है। दशा, वर्ग कुंडली, वक्री/अस्त स्थिति और मुहूर्त के लिए अलग सत्यापित गणना व आचार्य समीक्षा आवश्यक है।"),
    }

def parse_local_datetime(day: str, clock: str, timezone_name: str) -> datetime:
    """Parse local civil birth time and reject DST gaps/folds that need user disambiguation."""
    if not all(isinstance(value, str) and value.strip()
               for value in (day, clock, timezone_name)):
        raise ValueError("Birth date, birth time and IANA timezone must be non-empty strings.")
    try:
        zone = ZoneInfo(timezone_name)
        parsed_day = date.fromisoformat(day)
        parsed_time = time.fromisoformat(clock)
    except (ValueError, ZoneInfoNotFoundError) as exc:
        raise ValueError("Use valid ISO date, local time and IANA timezone (e.g. Asia/Kolkata).") from exc
    if parsed_time.tzinfo is not None:
        raise ValueError("Enter local birth time without an embedded UTC offset; select an IANA timezone.")

    naive = datetime.combine(parsed_day, parsed_time)
    candidates = [naive.replace(tzinfo=zone, fold=fold) for fold in (0, 1)]
    valid = []
    for candidate in candidates:
        round_trip = candidate.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None)
        if round_trip == naive:
            valid.append(candidate)
    if not valid:
        raise ValueError("This local birth time does not exist because of a timezone clock change.")
    if len(valid) == 2 and valid[0].utcoffset() != valid[1].utcoffset():
        raise ValueError("This local birth time is ambiguous because of a timezone clock change; provide an unambiguous time.")
    return valid[0]
