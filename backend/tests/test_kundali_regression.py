"""Deterministic API regression tests for the Kundali/Jyotish starter engine.

These tests protect response shape and internal arithmetic invariants. They do NOT
certify astronomical accuracy, Lahiri ayanamsa, regional conventions, or predictions.
Run from the repository root with: pytest -q backend/tests/test_kundali_regression.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from main import app  # noqa: E402
from ashtakoot import NatalMoon, calculate_ashtakoot  # noqa: E402

client = TestClient(app)

GROOM = {
    "birth_date": "2000-01-01",
    "birth_time": "12:00",
    "latitude": 0.0,
    "longitude": 0.0,
    "timezone": "Asia/Kolkata",
    "engine": "approximate",
}
BRIDE = {
    "birth_date": "2001-02-03",
    "birth_time": "04:05",
    "latitude": 10.0,
    "longitude": 20.0,
    "timezone": "Asia/Kolkata",
    "engine": "approximate",
}


def _assert_chart_invariants(chart: dict) -> None:
    assert chart["timezone"] == "Asia/Kolkata"
    assert chart["data_retention"] == "not_stored_by_this_endpoint"
    assert chart["engine"]["status"] == "approximate"
    assert 0.0 <= chart["lagna"]["longitude_degrees"] < 360.0
    assert len(chart["houses"]) == 12
    assert [house["number"] for house in chart["houses"]] == list(range(1, 13))
    assert set(chart["planets"]) >= {
        "Sun", "Moon", "Mercury", "Venus", "Mars",
        "Jupiter", "Saturn", "Rahu", "Ketu",
    }
    assigned = []
    for planet, data in chart["planets"].items():
        longitude = data["longitude_degrees"]
        assert math.isfinite(longitude), planet
        assert 0.0 <= longitude < 360.0, planet
        assert 1 <= data["house"] <= 12, planet
        assert 1 <= data["nakshatra_pada"] <= 4, planet
        assert data["rashi"]
        assert data["nakshatra"]
        assigned.append(planet)
    house_planets = [planet for house in chart["houses"] for planet in house["planets"]]
    assert sorted(house_planets) == sorted(assigned)


def test_groom_and_bride_kundli_api_invariants() -> None:
    for payload in (GROOM, BRIDE):
        response = client.post("/api/kundli/calculate", json=payload)
        assert response.status_code == 200, response.text
        _assert_chart_invariants(response.json())


def test_kundli_calculation_is_deterministic_for_same_input() -> None:
    first = client.post("/api/kundli/calculate", json=GROOM)
    second = client.post("/api/kundli/calculate", json=GROOM)
    assert first.status_code == second.status_code == 200
    a, b = first.json(), second.json()
    assert a["lagna"] == b["lagna"]
    assert a["planets"] == b["planets"]
    assert a["houses"] == b["houses"]


def test_invalid_timezone_and_engine_are_rejected() -> None:
    bad_timezone = {**GROOM, "timezone": "Not/A_Real_Zone"}
    response = client.post("/api/kundli/calculate", json=bad_timezone)
    assert response.status_code == 422
    bad_engine = {**GROOM, "engine": "made_up"}
    response = client.post("/api/kundli/calculate", json=bad_engine)
    assert response.status_code == 422


def test_ashtakoota_match_uses_server_calculated_moons_and_bounded_scores() -> None:
    response = client.post(
        "/api/kundli/match",
        json={"groom": GROOM, "bride": BRIDE, "gana_cancellation": False},
    )
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["max_score"] == 36.0
    assert 0.0 <= result["total_score"] <= 36.0
    assert len(result["koots"]) == 8
    assert math.isclose(
        sum(item["score"] for item in result["koots"]),
        result["total_score"],
        abs_tol=1e-9,
    )
    assert math.isclose(
        sum(item["max_score"] for item in result["koots"]),
        36.0,
        abs_tol=1e-9,
    )
    groom_chart = client.post("/api/kundli/calculate", json=GROOM).json()
    bride_chart = client.post("/api/kundli/calculate", json=BRIDE).json()
    # Match metadata keeps 8 decimals; public chart display intentionally rounds to 4.
    assert math.isclose(
        result["groom"]["moon_sidereal_longitude_degrees"],
        groom_chart["planets"]["Moon"]["longitude_degrees"],
        abs_tol=0.00005,
    )
    assert math.isclose(
        result["bride"]["moon_sidereal_longitude_degrees"],
        bride_chart["planets"]["Moon"]["longitude_degrees"],
        abs_tol=0.00005,
    )
    assert result["calculation_provenance"]["vedic_certification"] is False
    assert result["data_retention"] == "not_stored_by_this_endpoint"


def test_advanced_jyotish_exposes_varga_and_nested_vimshottari_structure() -> None:
    response = client.post("/api/jyotish/advanced", json=GROOM)
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["data_retention"] == "not_stored_by_this_endpoint"
    assert "Moon" in result["navamsa_d9"]
    assert "d7_saptamsa" in result["divisional_charts"]
    assert "Moon" in result["divisional_charts"]["d7_saptamsa"]
    vim = result["vimshottari"]
    assert len(vim["mahadasha_periods"]) == 9
    assert vim["birth_period"]
    assert vim["birth_antardasha"]
    assert vim["birth_pratyantardasha"]
    for mahadasha in vim["mahadasha_periods"]:
        assert len(mahadasha["antardashas"]) == 9
        for antardasha in mahadasha["antardashas"]:
            assert len(antardasha["pratyantardashas"]) == 9


def test_jpl_mode_fails_closed_when_optional_dependencies_are_missing() -> None:
    status = client.get("/api/astronomy/status")
    assert status.status_code == 200
    readiness = status.json()
    if not readiness["jpl_ready"]:
        response = client.post("/api/kundli/calculate", json={**GROOM, "engine": "jpl"})
        assert response.status_code == 503


def _moon_at(longitude: float) -> NatalMoon:
    span = 360.0 / 27.0
    return NatalMoon(
        rashi=int(longitude // 30.0),
        nakshatra=min(26, int(longitude / span)),
        nakshatra_pada=min(4, int((longitude % span) / (span / 4.0)) + 1),
        sidereal_longitude_degrees=longitude,
    )


def test_ashtakoota_all_324_by_324_inputs_stay_within_score_contract() -> None:
    moons = [
        NatalMoon(rashi=rashi, nakshatra=nakshatra)
        for rashi in range(12)
        for nakshatra in range(27)
    ]
    for groom in moons:
        for bride in moons:
            result = calculate_ashtakoot(groom, bride)
            assert len(result["koots"]) == 8
            assert result["max_score"] == 36.0
            assert 0.0 <= result["total_score"] <= 36.0
            assert math.isclose(
                sum(item["score"] for item in result["koots"]),
                result["total_score"],
                abs_tol=1e-9,
            )
            assert all(
                0.0 <= item["score"] <= item["max_score"]
                for item in result["koots"]
            )


def test_vashya_fifteen_degree_sign_subdivisions_are_applied() -> None:
    sagittarius_before = _moon_at(254.999)
    sagittarius_after = _moon_at(255.001)
    sagittarius = calculate_ashtakoot(sagittarius_before, sagittarius_after)
    assert "human ↔ quadruped" in sagittarius["koots"][1]["description"]

    capricorn_before = _moon_at(284.999)
    capricorn_after = _moon_at(285.001)
    capricorn = calculate_ashtakoot(capricorn_before, capricorn_after)
    assert "quadruped ↔ water" in capricorn["koots"][1]["description"]
