#!/usr/bin/env python3
"""Private, local-only acceptance check for two birth charts.

Birth details are supplied at runtime and are never written to disk or committed.
"""
from __future__ import annotations

import argparse
import json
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

    koots = result.get("koots")
    if not isinstance(koots, list) or len(koots) != 8:
        print("Invalid response: expected exactly eight koot records.", file=sys.stderr)
        return 3
    total = result.get("total_score")
    maximum = result.get("max_score")
    if maximum != 36.0 or not isinstance(total, (int, float)) or not 0 <= total <= 36:
        print("Invalid response: score must be within 0..36 and max_score must be 36.", file=sys.stderr)
        return 3
    if abs(sum(float(k.get("score", -999)) for k in koots) - total) > 1e-9:
        print("Invalid response: total does not equal the sum of the eight koot scores.", file=sys.stderr)
        return 3
    if result.get("data_retention") != "not_stored_by_this_endpoint":
        print("Warning: API did not return the expected no-storage marker.", file=sys.stderr)
    if result.get("calculation_provenance", {}).get("vedic_certification") is not False:
        print("Warning: expected explicit non-certified Vedic status is missing.", file=sys.stderr)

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
