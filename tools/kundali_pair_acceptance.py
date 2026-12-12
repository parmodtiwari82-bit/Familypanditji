#!/usr/bin/env python3
"""Private, local-only acceptance check for two birth charts.

Birth details are supplied at runtime and are never written to disk or committed.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def birth_payload(date: str, time: str, latitude: float, longitude: float,
                  timezone: str, engine: str) -> dict:
    return {
        "birth_date": date,
        "birth_time": time,
        "latitude": latitude,
        "longitude": longitude,
        "timezone": timezone,
        "engine": engine,
    }


def validate_match_response(result: dict) -> None:
    """Fail closed unless the pair response is complete and internally consistent."""
    if not isinstance(result, dict):
        raise ValueError("API response must be a JSON object.")

    expected_names = (
        "Varna", "Vashya", "Tara", "Yoni",
        "Graha Maitri", "Gana", "Bhakoot", "Nadi",
    )
    koots = result.get("koots")
    if not isinstance(koots, list) or len(koots) != 8:
        raise ValueError("Expected exactly eight koota records.")
    if any(not isinstance(item, dict) for item in koots):
        raise ValueError("Every koota record must be an object.")
    if tuple(item.get("name") for item in koots) != expected_names:
        raise ValueError("Koota names/order do not match the eight-koota contract.")

    for item in koots:
        score, cap = item.get("score"), item.get("max_score")
        if (isinstance(score, bool) or not isinstance(score, (int, float))
                or not math.isfinite(score) or isinstance(cap, bool)
                or not isinstance(cap, (int, float)) or not math.isfinite(cap)
                or cap <= 0 or score < 0 or score > cap):
            raise ValueError(f"Invalid score bounds for koota {item.get('name')}.")

    total, maximum = result.get("total_score"), result.get("max_score")
    if (isinstance(total, bool) or not isinstance(total, (int, float))
            or not math.isfinite(total) or total < 0 or total > 36
            or maximum != 36.0):
        raise ValueError("Total must be finite and within 0..36; max_score must be 36.")
    if abs(sum(float(item["score"]) for item in koots) - total) > 1e-9:
        raise ValueError("Total does not equal the sum of the eight koota scores.")
    if abs(sum(float(item["max_score"]) for item in koots) - 36.0) > 1e-9:
        raise ValueError("The eight koota maxima must sum to 36.")

    if result.get("data_retention") != "not_stored_by_this_endpoint":
        raise ValueError("Missing explicit no-storage marker.")
    if result.get("calculation_status") != "computed_from_local_chart_engine_not_vedic_certified":
        raise ValueError("Missing or unexpected calculation-status disclosure.")
    provenance = result.get("calculation_provenance")
    if not isinstance(provenance, dict) or provenance.get("vedic_certification") is not False:
        raise ValueError("Missing explicit non-certified Vedic provenance.")
    if provenance.get("ayanamsa_status") != "not_independently_validated":
        raise ValueError("Missing independent-ayanamsa validation disclosure.")
    engines = provenance.get("astronomy_engine_by_person")
    if not isinstance(engines, dict):
        raise ValueError("Missing per-person astronomy engine provenance.")

    for person in ("groom", "bride"):
        details = result.get(person)
        engine = engines.get(person)
        longitude = details.get("moon_sidereal_longitude_degrees") if isinstance(details, dict) else None
        if (not isinstance(engine, dict) or not engine.get("id")
                or isinstance(longitude, bool) or not isinstance(longitude, (int, float))
                or not math.isfinite(longitude) or not 0 <= longitude < 360):
            raise ValueError(f"Missing or invalid {person} Moon/engine provenance.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-url", default="http://127.0.0.1:8000")
    parser.add_argument("--groom-date", required=True)
    parser.add_argument("--groom-time", required=True)
    parser.add_argument("--bride-date", required=True)
    parser.add_argument("--bride-time", required=True)
    parser.add_argument("--latitude", type=float, required=True)
    parser.add_argument("--longitude", type=float, required=True)
    parser.add_argument("--timezone", default="Asia/Kolkata")
    parser.add_argument("--engine", choices=("auto", "approximate", "jpl"), default="jpl")
    parser.add_argument("--gana-cancellation", action="store_true",
                        help="Opt in to the separately disclosed Gana cancellation note.")
    args = parser.parse_args()

    person = lambda date, time: birth_payload(
        date, time, args.latitude, args.longitude, args.timezone, args.engine
    )
    payload = {
        "groom": person(args.groom_date, args.groom_time),
        "bride": person(args.bride_date, args.bride_time),
        "gana_cancellation": args.gana_cancellation,
    }
    request = Request(
        args.api_url.rstrip("/") + "/api/kundli/match",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=90) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        print(f"API returned HTTP {exc.code}: {detail}", file=sys.stderr)
        return 2
    except (URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"Could not complete local API request: {exc}", file=sys.stderr)
        return 2

    try:
        validate_match_response(result)
    except ValueError as exc:
        print(f"Invalid match response: {exc}", file=sys.stderr)
        return 3

    # Bind the validated response fields before assembling the report. Keep this
    # after validation so malformed API payloads cannot leak into report output.
    total = result["total_score"]
    maximum = result["max_score"]
    koots = result["koots"]

    report = {
        "status": "local_pair_acceptance_response_validated",
        "total_score": total,
        "max_score": maximum,
        "koots": koots,
        "doshas": result.get("doshas"),
        "parihara": result.get("parihara"),
        "groom": result.get("groom"),
        "bride": result.get("bride"),
        "calculation_provenance": result.get("calculation_provenance"),
        "warnings": result.get("warnings", []),
        "calculation_status": result.get("calculation_status"),
        "data_retention": result.get("data_retention"),
        "note": "Response structure checked locally; this does not certify the ayanamsa or tradition-specific rules.",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
