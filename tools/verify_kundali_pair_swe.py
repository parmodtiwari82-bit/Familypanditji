#!/usr/bin/env python3
"""Run a private two-person Kundali + Ashtakoota audit against Swiss Ephemeris.

Birth details may be entered through hidden interactive prompts or command-line
arguments. Interactive mode avoids placing them in shell history and process
arguments. Details are sent only to the explicitly selected Family Pandit Ji API
and are never written to disk by this script. The API must be localhost unless
--allow-remote-api is explicitly supplied.
"""
from __future__ import annotations

import argparse
import getpass
import json
import math
import subprocess
import sys
from pathlib import Path
from urllib.parse import urljoin

import httpx

from compare_kundali_swe import (
    APP_NAKSHATRAS_HI, APP_SIGNS_HI, NAKSHATRAS, position_metadata, validate_api_base,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", default="http://127.0.0.1:8000")
    parser.add_argument("--allow-remote-api", action="store_true")
    parser.add_argument(
        "--interactive", action="store_true",
        help="prompt privately for birth details instead of placing them in shell history/process arguments",
    )
    for person in ("groom", "bride"):
        parser.add_argument(f"--{person}-date")
        parser.add_argument(f"--{person}-time")
        parser.add_argument(f"--{person}-lat", type=float)
        parser.add_argument(f"--{person}-lon", type=float)
        parser.add_argument(f"--{person}-timezone", default="Asia/Kolkata")
    args = parser.parse_args()

    if args.interactive:
        if any(
            getattr(args, f"{person}_{field}") is not None
            for person in ("groom", "bride")
            for field in ("date", "time", "lat", "lon")
        ):
            parser.error("--interactive cannot be combined with individual birth-detail arguments")
        for person, label in (("groom", "Groom"), ("bride", "Bride")):
            setattr(args, f"{person}_date", getpass.getpass(f"{label} birth date (YYYY-MM-DD): "))
            setattr(args, f"{person}_time", getpass.getpass(f"{label} birth time (HH:MM): "))
            setattr(args, f"{person}_lat", float(getpass.getpass(f"{label} latitude: ")))
            setattr(args, f"{person}_lon", float(getpass.getpass(f"{label} longitude: ")))
    else:
        missing = [
            f"--{person}-{field}"
            for person in ("groom", "bride")
            for field in ("date", "time", "lat", "lon")
            if getattr(args, f"{person}_{field}") is None
        ]
        if missing:
            parser.error("missing required birth-detail arguments: " + ", ".join(missing)
                         + "; alternatively use --interactive")

    try:
        api_base = validate_api_base(args.api, args.allow_remote_api)
    except ValueError as exc:
        parser.error(str(exc))

    compare_script = Path(__file__).resolve().parent / "compare_kundali_swe.py"
    charts: dict[str, dict] = {}
    chart_failures: list[str] = []
    payload: dict[str, dict] = {}

    for person in ("groom", "bride"):
        date = getattr(args, f"{person}_date")
        time = getattr(args, f"{person}_time")
        lat = getattr(args, f"{person}_lat")
        lon = getattr(args, f"{person}_lon")
        timezone = getattr(args, f"{person}_timezone")
        payload[person] = {
            "birth_date": date, "birth_time": time, "latitude": lat,
            "longitude": lon, "timezone": timezone, "engine": "jpl",
        }
        command = [
            sys.executable, str(compare_script),
            "--api", api_base.rstrip("/"), "--stdin-json",
        ]
        if args.allow_remote_api:
            command.append("--allow-remote-api")
        private_input = {
            "date": date, "time": time, "lat": lat, "lon": lon,
            "timezone": timezone,
        }
        completed = subprocess.run(
            command, input=json.dumps(private_input), capture_output=True,
            text=True, check=False,
        )
        try:
            charts[person] = json.loads(completed.stdout)
        except json.JSONDecodeError:
            print(f"{person} chart audit did not return a JSON report.", file=sys.stderr)
            if completed.stderr:
                print(completed.stderr, file=sys.stderr)
            return 3
        if completed.returncode != 0:
            chart_failures.append(person)

    try:
        response = httpx.post(
            urljoin(api_base, "api/kundli/match"), json=payload, timeout=90.0,
        )
        response.raise_for_status()
        match = response.json()
    except Exception as exc:
        print(f"Family Pandit Ji Guna Milan API request failed: {exc}", file=sys.stderr)
        return 4

    koots = match.get("koots")
    expected_koots = (
        ("Varna", 1.0), ("Vashya", 2.0), ("Tara", 3.0), ("Yoni", 4.0),
        ("Graha Maitri", 5.0), ("Gana", 6.0), ("Bhakoot", 7.0), ("Nadi", 8.0),
    )
    if not isinstance(koots, list) or len(koots) != len(expected_koots):
        print("API did not return exactly eight Ashtakoota results.", file=sys.stderr)
        return 5
    for item, (expected_name, expected_max) in zip(koots, expected_koots):
        try:
            score = float(item["score"])
            max_score = float(item["max_score"])
        except (KeyError, TypeError, ValueError):
            print("An Ashtakoota result is missing numeric score fields.", file=sys.stderr)
            return 5
        if item.get("name") != expected_name or not math.isfinite(score) or not math.isfinite(max_score):
            print("Ashtakoota result names or numeric values are invalid.", file=sys.stderr)
            return 5
        if abs(max_score - expected_max) > 1e-9 or score < 0.0 or score > max_score:
            print(f"Invalid score range for {expected_name}.", file=sys.stderr)
            return 5
    try:
        reported_max = float(match["max_score"])
        reported_total = float(match["total_score"])
    except (KeyError, TypeError, ValueError):
        print("API did not return numeric total and maximum scores.", file=sys.stderr)
        return 5
    if not math.isfinite(reported_max) or abs(reported_max - 36.0) > 1e-9:
        print("API did not report the expected 36-point maximum.", file=sys.stderr)
        return 5
    if not math.isfinite(reported_total) or not 0.0 <= reported_total <= reported_max:
        print("API returned an invalid overall Guna Milan score.", file=sys.stderr)
        return 5

    moon_checks = {}
    for person in ("groom", "bride"):
        natal = match.get(person, {})
        moon = natal.get("moon_sidereal_longitude_degrees")
        if moon is None:
            print(f"{person} match response is missing natal Moon longitude.", file=sys.stderr)
            return 5
        moon_row = next(
            (row for row in charts[person].get("differences", []) if row.get("point") == "Moon"),
            None,
        )
        if moon_row is None:
            print(f"{person} Swiss chart report is missing its Moon row.", file=sys.stderr)
            return 5
        chart_moon = float(moon_row["family_pandit_ji_deg"])
        swiss_moon = float(moon_row["swiss_lahiri_deg"])
        moon_delta = abs((float(moon) - chart_moon + 180.0) % 360.0 - 180.0)
        swiss_delta = abs((chart_moon - swiss_moon + 180.0) % 360.0 - 180.0)
        # The chart comparison report rounds displayed longitudes to six decimals;
        # allow half a unit in the last displayed place when checking endpoint coherence.
        if moon_delta > 1e-6:
            print(f"{person} Guna Milan Moon does not match its Kundali chart.", file=sys.stderr)
            return 5
        # Guna Milan must use the independently checked Swiss Moon, not merely
        # agree with another output from the same app calculation pipeline.
        if swiss_delta > 0.05:
            print(
                f"{person} Kundali Moon differs from Swiss Ephemeris by "
                f"{swiss_delta:.6f} degrees; refusing to validate Guna Milan.",
                file=sys.stderr,
            )
            return 5
        if charts[person].get("all_points_within_tolerance") is not True:
            print(f"{person} full chart did not pass the Swiss Ephemeris tolerance.", file=sys.stderr)
            return 5

        # Independently validate the metadata that actually feeds Ashtakoota.
        swiss_metadata = position_metadata(swiss_moon)
        expected_rashi_hi = APP_SIGNS_HI[int(swiss_moon // 30.0)]
        expected_nakshatra_hi = APP_NAKSHATRAS_HI[
            NAKSHATRAS.index(str(swiss_metadata["nakshatra"]))
        ]
        actual_rashi = natal.get("moon_rashi")
        actual_nakshatra = natal.get("moon_nakshatra")
        actual_pada = natal.get("moon_nakshatra_pada")
        metadata_mismatches = []
        if actual_rashi != expected_rashi_hi:
            metadata_mismatches.append("rashi")
        if actual_nakshatra != expected_nakshatra_hi:
            metadata_mismatches.append("nakshatra")
        if actual_pada != swiss_metadata["pada"]:
            metadata_mismatches.append("pada")
        if metadata_mismatches:
            print(
                f"{person} Guna Milan Moon metadata differs from independent Swiss "
                f"positions: {', '.join(metadata_mismatches)}.", file=sys.stderr
            )
            return 5

        moon_checks[person] = {
            "moon_sidereal_longitude_degrees": moon,
            "moon_rashi": actual_rashi,
            "moon_nakshatra": actual_nakshatra,
            "moon_nakshatra_pada": actual_pada,
            "swiss_reference_metadata": swiss_metadata,
            "metadata_match_passed": True,
            "chart_match_delta_degrees": moon_delta,
            "chart_swiss_comparison_passed": charts[person].get("all_points_within_tolerance") is True,
        }

    if abs(sum(float(item["score"]) for item in koots) - reported_total) > 1e-8:
        print("Ashtakoota component scores do not sum to the reported total.", file=sys.stderr)
        return 5

    # Re-run the app's pinned scorer using Moon signs/stars derived from the
    # independent Swiss longitudes. This checks API wiring and score integrity;
    # it is deliberately NOT presented as an independent Jyotish-table oracle.
    backend_dir = Path(__file__).resolve().parents[1] / "backend"
    sys.path.insert(0, str(backend_dir))
    try:
        from ashtakoot import NatalMoon, calculate_ashtakoot
        from advanced_jyotish import divisional_sign
        from vedic_calc import SIGNS
        swiss_natal = {}
        for person in ("groom", "bride"):
            row = next(
                item for item in charts[person].get("differences", [])
                if item.get("point") == "Moon"
            )
            swiss_longitude = float(row["swiss_lahiri_deg"])
            swiss_meta = position_metadata(swiss_longitude)
            lagna_row = next(
                item for item in charts[person].get("differences", [])
                if item.get("point") == "Lagna"
            )
            swiss_lagna = float(lagna_row["swiss_lahiri_deg"])
            swiss_navamsa = divisional_sign(swiss_longitude, 9, "navamsa")
            swiss_natal[person] = NatalMoon(
                rashi=int(swiss_longitude // 30.0),
                nakshatra=NAKSHATRAS.index(str(swiss_meta["nakshatra"])),
                lagna_rashi=int(swiss_lagna // 30.0),
                navamsa_rashi=SIGNS.index(swiss_navamsa),
                nakshatra_pada=int(swiss_meta["pada"]),
                sidereal_longitude_degrees=swiss_longitude,
            )
        reference_scores = calculate_ashtakoot(
            swiss_natal["groom"], swiss_natal["bride"]
        )
    except Exception as exc:
        print(f"Could not independently reconstruct Swiss-derived Moon inputs: {exc}", file=sys.stderr)
        return 5

    reference_koots = reference_scores.get("koots", [])
    if not isinstance(reference_koots, list) or len(reference_koots) != len(expected_koots):
        print("Swiss-derived scorer did not return exactly eight Ashtakoota results.", file=sys.stderr)
        return 5
    if abs(float(reference_scores.get("max_score", 0.0)) - 36.0) > 1e-9:
        print("Swiss-derived scorer did not report the expected 36-point maximum.", file=sys.stderr)
        return 5

    score_mismatches = []
    for actual, expected in zip(koots, reference_koots):
        if actual.get("name") != expected["name"] or abs(
            float(actual["score"]) - float(expected["score"])
        ) > 1e-9:
            score_mismatches.append(actual.get("name", "unknown"))
    if score_mismatches or abs(
        reported_total - float(reference_scores["total_score"])
    ) > 1e-9:
        print(
            "API Ashtakoota scores differ from recomputation using Swiss-derived Moon inputs: "
            + ", ".join(score_mismatches or ["total"]),
            file=sys.stderr,
        )
        return 5

    # Cancellation and dosha flags are part of the result contract too; compare
    # them against the independently Swiss-derived ascendant and Moon inputs.
    if match.get("doshas") != reference_scores.get("doshas"):
        print("API dosha flags differ from Swiss-derived reference inputs.", file=sys.stderr)
        return 5
    if match.get("parihara") != reference_scores.get("parihara"):
        print("API parihara flags differ from Swiss-derived reference inputs.", file=sys.stderr)
        return 5
    if match.get("cancellations") != reference_scores.get("cancellations"):
        print("API cancellation details differ from Swiss-derived reference inputs.", file=sys.stderr)
        return 5

    provenance = match.get("calculation_provenance", {})
    report = {
        "groom_chart_swiss_comparison": charts["groom"],
        "bride_chart_swiss_comparison": charts["bride"],
        "guna_milan": {
            "total_score": match.get("total_score"),
            "max_score": match.get("max_score"),
            "koots": koots,
            "doshas": match.get("doshas"),
            "moon_metadata": moon_checks,
            "data_retention": match.get("data_retention"),
            "calculation_status": match.get("calculation_status"),
            "calculation_provenance": provenance,
        },
        "all_swiss_chart_points_passed": not chart_failures,
        "note": "Swiss comparison and Ashtakoota scoring are separate checks; this report is not a marriage verdict or tradition-specific certification.",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if chart_failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
