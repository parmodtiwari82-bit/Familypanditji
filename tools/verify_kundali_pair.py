#!/usr/bin/env python3
"""End-to-end private verification of two Family Pandit Ji Kundalis and Guna Milan.

Birth details are supplied only as local CLI arguments and sent only to the
explicit --api URL. Nothing is written to disk. Requires httpx and optional
pyswisseph (oracle only; not an app runtime dependency).
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

import httpx

PLANETS = {
    "Sun": 0, "Moon": 1, "Mercury": 2, "Venus": 3,
    "Mars": 4, "Jupiter": 5, "Saturn": 6,
}
POINTS = ("Lagna", *PLANETS.keys(), "Rahu", "Ketu")
TOLERANCE_DEGREES = 0.05


def angular_difference(a: float, b: float) -> float:
    return abs((a - b + 180.0) % 360.0 - 180.0)


def payload_for(args: argparse.Namespace, prefix: str) -> dict:
    return {
        "birth_date": getattr(args, f"{prefix}_date"),
        "birth_time": getattr(args, f"{prefix}_time"),
        "latitude": args.lat,
        "longitude": args.lon,
        "timezone": args.timezone,
        "engine": "jpl",
    }


def swiss_reference(payload: dict, swe) -> dict[str, float]:
    local = datetime.fromisoformat(
        f"{payload['birth_date']}T{payload['birth_time']}"
    ).replace(tzinfo=ZoneInfo(payload["timezone"]))
    utc = local.astimezone(ZoneInfo("UTC"))
    jd_ut = swe.julday(
        utc.year, utc.month, utc.day,
        utc.hour + utc.minute / 60.0 + utc.second / 3600.0,
    )
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL
    result = {}
    for name, body in PLANETS.items():
        values, returned_flags = swe.calc_ut(jd_ut, body, flags)
        if not (returned_flags & swe.FLG_SWIEPH):
            raise RuntimeError(
                f"Swiss Ephemeris files were not used for {name}; "
                "the calculation may have silently fallen back to Moshier."
            )
        result[name] = values[0] % 360.0
    node, returned_flags = swe.calc_ut(jd_ut, swe.MEAN_NODE, flags)
    if not (returned_flags & swe.FLG_SWIEPH):
        raise RuntimeError(
            "Swiss Ephemeris files were not used for the mean node; "
            "the calculation may have silently fallen back to Moshier."
        )
    result["Rahu"] = node[0] % 360.0
    result["Ketu"] = (result["Rahu"] + 180.0) % 360.0
    _cusps, ascmc = swe.houses_ex(
        jd_ut, payload["latitude"], payload["longitude"], b"P", swe.FLG_SIDEREAL
    )
    result["Lagna"] = ascmc[0] % 360.0
    return result


def app_positions(chart: dict) -> dict[str, float]:
    result = {
        name: float(chart["planets"][name]["longitude_degrees"])
        for name in PLANETS
    }
    result["Rahu"] = float(chart["planets"]["Rahu"]["longitude_degrees"])
    result["Ketu"] = float(chart["planets"]["Ketu"]["longitude_degrees"])
    result["Lagna"] = float(chart["lagna"]["longitude_degrees"])
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", required=True, help="Family Pandit Ji API base URL")
    parser.add_argument("--groom-date", required=True, help="Groom local date YYYY-MM-DD")
    parser.add_argument("--groom-time", required=True, help="Groom local time HH:MM")
    parser.add_argument("--bride-date", required=True, help="Bride local date YYYY-MM-DD")
    parser.add_argument("--bride-time", required=True, help="Bride local time HH:MM")
    parser.add_argument("--lat", required=True, type=float)
    parser.add_argument("--lon", required=True, type=float)
    parser.add_argument("--timezone", default="Asia/Kolkata")
    parser.add_argument("--tolerance", type=float, default=TOLERANCE_DEGREES)
    args = parser.parse_args()

    if not 0 < args.tolerance <= 1:
        parser.error("--tolerance must be greater than 0 and at most 1 degree")
    try:
        import swisseph as swe
    except ImportError:
        print("Missing optional oracle dependency: python -m pip install pyswisseph", file=sys.stderr)
        return 2

    people = {
        "groom": payload_for(args, "groom"),
        "bride": payload_for(args, "bride"),
    }
    base = args.api.rstrip("/") + "/"
    report = {"reference": "Swiss Ephemeris Lahiri sidereal / mean node",
              "tolerance_degrees": args.tolerance, "people": {}, "match": None}
    failed = False

    try:
        with httpx.Client(timeout=90.0) as client:
            charts = {}
            for role, payload in people.items():
                response = client.post(urljoin(base, "api/kundli/calculate"), json=payload)
                response.raise_for_status()
                chart = response.json()
                engine = chart.get("engine", {})
                if engine.get("id") != "jpl_de440s_skyfield":
                    raise RuntimeError(
                        f"{role}: expected JPL DE440s engine, got {engine.get('id')!r}"
                    )
                charts[role] = chart
                actual = app_positions(chart)
                reference = swiss_reference(payload, swe)
                rows = []
                for point in POINTS:
                    delta = angular_difference(actual[point], reference[point])
                    ok = delta <= args.tolerance
                    failed |= not ok
                    rows.append({
                        "point": point,
                        "app_degrees": round(actual[point], 8),
                        "swiss_lahiri_degrees": round(reference[point], 8),
                        "absolute_difference_degrees": round(delta, 8),
                        "status": "PASS" if ok else "DIFF",
                    })
                report["people"][role] = {
                    "engine": engine,
                    "ayanamsa": chart.get("ayanamsa"),
                    "points": rows,
                    "all_points_within_tolerance": all(x["status"] == "PASS" for x in rows),
                }

            match_response = client.post(
                urljoin(base, "api/kundli/match"),
                json={"groom": people["groom"], "bride": people["bride"],
                      "gana_cancellation": False},
            )
            match_response.raise_for_status()
            match = match_response.json()
            moon_checks = {}
            for role in ("groom", "bride"):
                chart_moon = float(charts[role]["planets"]["Moon"]["longitude_degrees"])
                match_moon = float(match[role]["moon_sidereal_longitude_degrees"])
                delta = angular_difference(chart_moon, match_moon)
                ok = delta <= 0.0001
                failed |= not ok
                moon_checks[role] = {
                    "chart_moon_degrees": round(chart_moon, 8),
                    "match_moon_degrees": round(match_moon, 8),
                    "difference_degrees": round(delta, 8),
                    "status": "PASS" if ok else "DIFF",
                }
            report["match"] = {
                "total_score": match.get("total_score"),
                "max_score": match.get("max_score"),
                "koots": match.get("koots"),
                "doshas": match.get("doshas"),
                "parihara": match.get("parihara"),
                "calculation_provenance": match.get("calculation_provenance"),
                "moon_consistency_checks": moon_checks,
                "data_retention": match.get("data_retention"),
                "calculation_status": match.get("calculation_status"),
            }
    except Exception as exc:
        print(f"Verification could not complete: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 3

    report["overall_status"] = "PASS" if not failed else "FAIL"
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
