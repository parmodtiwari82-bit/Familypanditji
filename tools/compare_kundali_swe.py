#!/usr/bin/env python3
"""Compare Family Pandit Ji's JPL Kundali API with Swiss Ephemeris (Lahiri).

Install the optional oracle dependency separately:
    python -m pip install pyswisseph

Example (keep personal birth data on the local machine; do not commit it):
    python tools/compare_kundali_swe.py --api http://127.0.0.1:8000 \
      --date YYYY-MM-DD --time HH:MM --lat 26.4499 --lon 80.3319 \
      --timezone Asia/Kolkata

The script sends birth data only to the API URL explicitly supplied by the user.
It does not write birth data or results to disk.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from urllib.parse import urljoin, urlsplit
from zoneinfo import ZoneInfo

import httpx

PLANETS = {
    "Sun": 0, "Moon": 1, "Mercury": 2, "Venus": 3,
    "Mars": 4, "Jupiter": 5, "Saturn": 6,
}
TOLERANCE_DEGREES = 0.05
SIGNS = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces")
NAKSHATRAS = (
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
    "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha",
    "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha",
    "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
    "Uttara Bhadrapada", "Revati",
)

APP_SIGNS_HI = ("मेष", "वृषभ", "मिथुन", "कर्क", "सिंह", "कन्या",
                "तुला", "वृश्चिक", "धनु", "मकर", "कुम्भ", "मीन")
APP_NAKSHATRAS_HI = (
    "अश्विनी", "भरणी", "कृत्तिका", "रोहिणी", "मृगशिरा", "आर्द्रा",
    "पुनर्वसु", "पुष्य", "आश्लेषा", "मघा", "पूर्वा फाल्गुनी",
    "उत्तरा फाल्गुनी", "हस्त", "चित्रा", "स्वाती", "विशाखा",
    "अनुराधा", "ज्येष्ठा", "मूल", "पूर्वाषाढ़ा", "उत्तराषाढ़ा",
    "श्रवण", "धनिष्ठा", "शतभिषा", "पूर्वा भाद्रपद",
    "उत्तरा भाद्रपद", "रेवती",
)


def position_metadata(longitude: float) -> dict[str, object]:
    value = longitude % 360.0
    span = 360.0 / 27.0
    pada = min(4, int((value % span) / (span / 4.0)) + 1)
    return {
        "rashi": SIGNS[int(value // 30.0)],
        "nakshatra": NAKSHATRAS[min(26, int(value / span))],
        "pada": pada,
    }


def angular_difference(a: float, b: float) -> float:
    return abs((a - b + 180.0) % 360.0 - 180.0)


def validate_api_base(api: str, allow_remote: bool = False) -> str:
    """Prevent accidental transmission of private birth data to an arbitrary host."""
    parsed = urlsplit(api)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("--api must be an absolute HTTP(S) URL")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("--api must not contain credentials, query parameters or fragments")
    host = parsed.hostname.lower()
    loopback = host == "localhost" or host == "::1" or host.startswith("127.")
    if loopback:
        if parsed.scheme != "http":
            raise ValueError("Use plain HTTP for a local loopback API")
    elif not allow_remote or parsed.scheme != "https":
        raise ValueError(
            "Birth data is sent only to localhost by default. For a trusted remote "
            "HTTPS API, pass --allow-remote-api explicitly."
        )
    return api.rstrip("/") + "/"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", required=True, help="Family Pandit Ji API base URL")
    parser.add_argument("--date", help="Local birth date YYYY-MM-DD")
    parser.add_argument("--time", help="Local birth time HH:MM")
    parser.add_argument("--lat", type=float)
    parser.add_argument("--lon", type=float)
    parser.add_argument("--timezone", default="Asia/Kolkata")
    parser.add_argument("--stdin-json", action="store_true", help="read private birth details from standard input")
    parser.add_argument("--allow-remote-api", action="store_true", help="explicitly permit sending birth data to a trusted HTTPS API")
    args = parser.parse_args()

    if args.stdin_json:
        try:
            private_input = json.load(sys.stdin)
            args.date = private_input["date"]
            args.time = private_input["time"]
            args.lat = float(private_input["lat"])
            args.lon = float(private_input["lon"])
            args.timezone = private_input.get("timezone", "Asia/Kolkata")
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            parser.error(f"invalid private birth details on standard input: {exc}")
    elif any(value is None for value in (args.date, args.time, args.lat, args.lon)):
        parser.error("--date, --time, --lat and --lon are required unless --stdin-json is used")

    try:
        api_base = validate_api_base(args.api, args.allow_remote_api)
    except ValueError as exc:
        parser.error(str(exc))

    try:
        import swisseph as swe
    except ImportError:
        print("Missing optional dependency: install pyswisseph (not added to app runtime).", file=sys.stderr)
        return 2

    try:
        local = datetime.fromisoformat(f"{args.date}T{args.time}").replace(
            tzinfo=ZoneInfo(args.timezone)
        )
        utc = local.astimezone(ZoneInfo("UTC"))
        jd_ut = swe.julday(
            utc.year, utc.month, utc.day,
            utc.hour + utc.minute / 60.0 + utc.second / 3600.0,
        )
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL
        reference: dict[str, float] = {}
        for name, body in PLANETS.items():
            values, returned_flags = swe.calc_ut(jd_ut, body, flags)
            if not (returned_flags & swe.FLG_SWIEPH):
                raise RuntimeError(
                    f"Swiss Ephemeris files were not used for {name}; "
                    "the calculation may have silently fallen back to Moshier."
                )
            reference[name] = values[0] % 360.0
        mean_node, returned_flags = swe.calc_ut(jd_ut, swe.MEAN_NODE, flags)
        if not (returned_flags & swe.FLG_SWIEPH):
            raise RuntimeError(
                "Swiss Ephemeris files were not used for the mean node; "
                "the calculation may have silently fallen back to Moshier."
            )
        reference["Rahu"] = mean_node[0] % 360.0
        reference["Ketu"] = (reference["Rahu"] + 180.0) % 360.0
        _cusps, ascmc = swe.houses_ex(
            jd_ut, args.lat, args.lon, b"P", swe.FLG_SIDEREAL
        )
        reference["Lagna"] = ascmc[0] % 360.0
    except Exception as exc:
        print(f"Swiss Ephemeris calculation failed: {exc}", file=sys.stderr)
        return 2

    payload = {
        "birth_date": args.date, "birth_time": args.time,
        "latitude": args.lat, "longitude": args.lon,
        "timezone": args.timezone, "engine": "jpl",
    }
    endpoint = urljoin(api_base, "api/kundli/calculate")
    try:
        response = httpx.post(endpoint, json=payload, timeout=60.0)
        response.raise_for_status()
        chart = response.json()
    except Exception as exc:
        print(f"Family Pandit Ji API request failed: {exc}", file=sys.stderr)
        return 3

    actual = {
        name: float(chart["planets"][name]["longitude_degrees"])
        for name in PLANETS
    }
    actual["Rahu"] = float(chart["planets"]["Rahu"]["longitude_degrees"])
    actual["Ketu"] = float(chart["planets"]["Ketu"]["longitude_degrees"])
    actual["Lagna"] = float(chart["lagna"]["longitude_degrees"])

    engine = chart.get("engine", {})
    if engine.get("id") != "jpl_de440s_skyfield":
        print(
            "Refusing comparison: Family Pandit Ji did not report the JPL DE440s engine "
            f"(reported: {engine.get('id')!r}).",
            file=sys.stderr,
        )
        return 4

    rows = []
    failures = []
    for name in ("Lagna", *PLANETS.keys(), "Rahu", "Ketu"):
        delta = angular_difference(actual[name], reference[name])
        app_planet = chart["lagna"] if name == "Lagna" else chart["planets"][name]
        app_position = {
            "rashi": app_planet.get("rashi"),
            "nakshatra": app_planet.get("nakshatra"),
            "pada": app_planet.get("nakshatra_pada"),
        }
        swiss_position = position_metadata(reference[name])
        expected_app_rashi = APP_SIGNS_HI[int(reference[name] // 30.0)]
        expected_app_nakshatra = APP_NAKSHATRAS_HI[NAKSHATRAS.index(swiss_position["nakshatra"])]
        label_mismatches = []
        if app_position["rashi"] != expected_app_rashi:
            label_mismatches.append("rashi")
        if app_position["nakshatra"] != expected_app_nakshatra:
            label_mismatches.append("nakshatra")
        if app_position["pada"] != swiss_position["pada"]:
            label_mismatches.append("pada")
        status = "PASS" if delta <= TOLERANCE_DEGREES and not label_mismatches else "DIFF"
        rows.append({
            "point": name,
            "family_pandit_ji_deg": round(actual[name], 6),
            "family_pandit_ji_position": app_position,
            "swiss_lahiri_deg": round(reference[name], 6),
            "swiss_lahiri_position": swiss_position,
            "absolute_difference_deg": round(delta, 6),
            "label_mismatches": label_mismatches,
            "status": status,
        })
        if status != "PASS":
            failures.append(name)

    report = {
        "engine": engine,
        "family_pandit_ji_ayanamsa": chart.get("ayanamsa"),
        "family_pandit_ji_ayanamsa_degrees": chart.get("ayanamsa_degrees"),
        "reference": "Swiss Ephemeris files (SWIEPH required), Lahiri sidereal, geocentric positions, mean node",
        "tolerance_degrees": TOLERANCE_DEGREES,
        "all_points_within_tolerance": not failures,
        "differences": rows,
        "note": "A difference report is not a certification of regional Jyotish conventions.",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
