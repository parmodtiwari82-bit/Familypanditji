"""Deterministic Lagna and whole-sign house invariants for Kundli calculation."""
from datetime import datetime, timedelta, timezone

import pytest

from vedic_calc import ayanamsa_lahiri_approx, calculate_kundli


BIRTH = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)
POSITIONS = {
    "Sun": 280.0, "Moon": 120.0, "Mars": 210.0, "Mercury": 275.0,
    "Jupiter": 190.0, "Venus": 300.0, "Saturn": 185.0,
}


def test_tropical_ascendant_override_is_converted_to_sidereal_lagna():
    tropical_ascendant = 123.456789
    result = calculate_kundli(
        BIRTH, 26.4499, 80.3319, POSITIONS,
        ascendant_tropical_override=tropical_ascendant,
    )
    expected = (tropical_ascendant - ayanamsa_lahiri_approx(BIRTH)) % 360.0
    assert result["lagna"]["longitude_degrees"] == pytest.approx(expected, abs=0.00006)


def test_whole_sign_houses_are_ordered_and_cover_all_twelve_signs():
    result = calculate_kundli(BIRTH, 26.4499, 80.3319, POSITIONS,
                              ascendant_tropical_override=123.456789)
    houses = result["houses"]
    assert [house["number"] for house in houses] == list(range(1, 13))
    assert len({house["rashi"] for house in houses}) == 12
    assert houses[0]["rashi"] == result["lagna"]["rashi"]


def test_planet_house_assignments_match_whole_sign_sign_distance():
    result = calculate_kundli(BIRTH, 26.4499, 80.3319, POSITIONS,
                              ascendant_tropical_override=123.456789)
    houses = result["houses"]
    for planet, data in result["planets"].items():
        assert data["house"] in range(1, 13)
        assert planet in houses[data["house"] - 1]["planets"]
        assert data["rashi"] == houses[data["house"] - 1]["rashi"]


def test_same_instant_with_different_timezone_representation_has_same_lagna():
    utc_result = calculate_kundli(BIRTH, 26.4499, 80.3319, POSITIONS)
    offset_result = calculate_kundli(
        BIRTH.astimezone(timezone(timedelta(hours=5, minutes=30))),
        26.4499, 80.3319, POSITIONS,
    )
    assert offset_result["lagna"]["longitude_degrees"] == pytest.approx(
        utc_result["lagna"]["longitude_degrees"], abs=0.00006
    )


@pytest.mark.parametrize("bad_ascendant", [float("nan"), float("inf"), True, "123.4", None])
def test_invalid_tropical_ascendant_is_rejected_when_supplied(bad_ascendant):
    if bad_ascendant is None:
        return
    with pytest.raises(ValueError, match="ascendant tropical longitude"):
        calculate_kundli(BIRTH, 26.4499, 80.3319, POSITIONS,
                         ascendant_tropical_override=bad_ascendant)
