#!/usr/bin/env python3
"""Compare the local Skyfield+DE440s apparent longitudes with NASA/JPL Horizons.

This is an independent integration check, not a claim that Horizons and Skyfield
use identical planetary ephemeris releases or ecliptic precession/nutation
conventions. It intentionally uses the same geocentric apparent ecliptic-of-date
quantity and a conservative angular tolerance.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from precision_ephemeris import BODY_KEYS, calculate_tropical_longitudes

HORIZONS_IDS = {
    "Sun": "10",
    "Moon": "301",
    "Mercury": "1",
    "Venus": "2",
    "Mars": "4",       # Mars system barycenter, matching DE440s target
    "Jupiter": "5",    # Jupiter system barycenter
    "Saturn": "6",     # Saturn system barycenter
}
HORIZONS_URL = "https://ssd.jpl.nasa.gov/api/horizons.api"
DEFAULT_TOLERANCE_ARCSEC = 30.0


def circular_difference_degrees(left: float, right: float) -> float:
    return abs((left - right + 180.0) % 360.0 - 180.0)


def _parse_horizons_longitude(payload: dict) -> float:
    if payload.get("error"):
        raise RuntimeError(f"JPL Horizons API error: {payload['error']}")
    result = payload.get("result")
    if not isinstance(result, str) or "$$SOE" not in result or "$$EOE" not in result:
        raise RuntimeError("JPL Horizons response did not contain an ephemeris data block")
    header = result.split("$$SOE", 1)[0]
    if "ObsEcLon" not in header or "ObsEcLat" not in header:
        raise RuntimeError("JPL Horizons response did not identify quantity 31 (ObsEcLon/ObsEcLat)")
    data = result.split("$$SOE", 1)[1].split("$$EOE", 1)[0]
    rows = [line.strip() for line in data.splitlines() if line.strip()]
    if not rows:
        raise RuntimeError("JPL Horizons returned no data rows")
    values = next(csv.reader([rows[0]], skipinitialspace=True))
    numeric = []
    for value in values:
        try:
            number = float(value.strip())
        except (TypeError, ValueError):
            continue
        if math.isfinite(number):
            numeric.append(number)
    if len(numeric) < 2:
        raise RuntimeError(f"Could not parse longitude/latitude from Horizons row: {rows[0]!r}")
    longitude, latitude = numeric[-2:]
    if not 0.0 <= longitude < 360.0 or not -90.0 <= latitude <= 90.0:
        raise RuntimeError(f"Horizons returned invalid ecliptic coordinates: {longitude}, {latitude}")
    return longitude


def horizons_longitude(body_id: str, moment_utc: datetime, retries: int = 3) -> float:
    stop = moment_utc.replace(second=0, microsecond=0)
    start = moment_utc.replace(second=0, microsecond=0)
    # Reference fixtures use exact whole-minute instants, preventing any
    # interpolation or timestamp rounding between the two implementations.
    if moment_utc.second or moment_utc.microsecond:
        raise ValueError("Horizons comparison moments must be exact UTC minutes")
    from datetime import timedelta
    stop += timedelta(minutes=1)
    params = {
        "format": "json",
        "COMMAND": body_id,
        "OBJ_DATA": "NO",
        "MAKE_EPHEM": "YES",
        "EPHEM_TYPE": "OBSERVER",
        "CENTER": "500@399",
        "START_TIME": start.strftime("%Y-%m-%d %H:%M:%S"),
        "STOP_TIME": stop.strftime("%Y-%m-%d %H:%M:%S"),
        "STEP_SIZE": "1 m",
        "TIME_TYPE": "UT",
        "TIME_DIGITS": "FRACSEC",
        "CAL_FORMAT": "CAL",
        "ANG_FORMAT": "DEG",
        "CSV_FORMAT": "YES",
        "QUANTITIES": "31",
        "APPARENT": "AIRLESS",
    }
    url = HORIZONS_URL + "?" + urlencode(params)
    last_error = None
    for attempt in range(retries):
        try:
            request = Request(url, headers={"User-Agent": "FamilyPanditJi-ephemeris-validation/1.0"})
            with urlopen(request, timeout=45) as response:
                payload = json.load(response)
            return _parse_horizons_longitude(payload)
        except Exception as exc:
            last_error = exc
            if attempt + 1 < retries:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"Horizons request failed for target {body_id}: {last_error}") from last_error


def compare_epoch(moment: datetime, kernel: Path, tolerance_arcsec: float) -> list[dict]:
    if moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError("comparison moment must be timezone-aware")
    moment_utc = moment.astimezone(timezone.utc)
    skyfield_positions = calculate_tropical_longitudes(moment_utc, kernel)
    results = []
    for display_name, body_id in HORIZONS_IDS.items():
        skyfield_value = skyfield_positions[display_name]
        horizons_value = horizons_longitude(body_id, moment_utc)
        difference_arcsec = circular_difference_degrees(skyfield_value, horizons_value) * 3600.0
        row = {
            "body": display_name,
            "skyfield_de440s_longitude_deg": round(skyfield_value, 9),
            "jpl_horizons_longitude_deg": round(horizons_value, 9),
            "absolute_difference_arcsec": round(difference_arcsec, 3),
            "tolerance_arcsec": tolerance_arcsec,
        }
        print(json.dumps(row, sort_keys=True))
        if difference_arcsec > tolerance_arcsec:
            raise AssertionError(
                f"{display_name} differs from JPL Horizons by {difference_arcsec:.3f} arcsec "
                f"(limit {tolerance_arcsec:.3f})"
            )
        results.append(row)
        time.sleep(1.1)  # Respect the public Horizons service's request pacing.
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ephemeris", type=Path, required=True)
    parser.add_argument("--tolerance-arcsec", type=float, default=DEFAULT_TOLERANCE_ARCSEC)
    args = parser.parse_args()
    if not math.isfinite(args.tolerance_arcsec) or not 0 < args.tolerance_arcsec <= 300:
        parser.error("--tolerance-arcsec must be finite and in (0, 300]")
    if not args.ephemeris.is_file():
        parser.error(f"DE440s kernel does not exist: {args.ephemeris}")

    epochs = [
        datetime(1981, 12, 31, 19, 0, tzinfo=timezone.utc),  # 1982-01-01 00:30 Asia/Kolkata
        datetime(2026, 12, 9, 0, 0, tzinfo=timezone.utc),
    ]
    total = 0
    for index, moment in enumerate(epochs):
        names = list(HORIZONS_IDS) if index == 0 else ["Sun", "Moon"]
        print(f"Comparing {moment.isoformat()} against NASA/JPL Horizons")
        positions = calculate_tropical_longitudes(moment, args.ephemeris)
        for display_name in names:
            body_id = HORIZONS_IDS[display_name]
            reference = horizons_longitude(body_id, moment)
            difference = circular_difference_degrees(positions[display_name], reference) * 3600.0
            print(json.dumps({
                "epoch_utc": moment.isoformat(),
                "body": display_name,
                "skyfield_de440s_longitude_deg": round(positions[display_name], 9),
                "jpl_horizons_longitude_deg": round(reference, 9),
                "absolute_difference_arcsec": round(difference, 3),
                "tolerance_arcsec": args.tolerance_arcsec,
            }, sort_keys=True))
            if difference > args.tolerance_arcsec:
                raise SystemExit(
                    f"FAIL: {display_name} differs by {difference:.3f} arcsec "
                    f"(limit {args.tolerance_arcsec:.3f})"
                )
            total += 1
            time.sleep(1.1)
    print(f"PASS: {total} DE440s apparent-longitude comparisons within {args.tolerance_arcsec} arcsec.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
