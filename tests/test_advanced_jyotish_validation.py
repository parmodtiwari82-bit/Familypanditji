"""Direct-call validation for advanced Jyotish calculations."""
from datetime import datetime, timezone

import pytest

from advanced_jyotish import calculate_advanced_jyotish


BIRTH = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)


@pytest.mark.parametrize("latitude", [True, float("nan"), float("inf"), "26.4", None, -90.1, 90.1])
def test_advanced_jyotish_rejects_invalid_latitude(latitude):
    with pytest.raises(ValueError):
        calculate_advanced_jyotish(BIRTH, latitude, 80.3)


@pytest.mark.parametrize("longitude", [True, float("nan"), float("-inf"), "80.3", None, -180.1, 180.1])
def test_advanced_jyotish_rejects_invalid_longitude(longitude):
    with pytest.raises(ValueError):
        calculate_advanced_jyotish(BIRTH, 26.4, longitude)


@pytest.mark.parametrize("override", [{}, [], {"Moon": float("nan")}, {"Moon": True},
                                      {"Moon": "12.5"}, {" ": 12.5}])
def test_advanced_jyotish_rejects_malformed_tropical_positions(override):
    with pytest.raises(ValueError):
        calculate_advanced_jyotish(BIRTH, 26.4, 80.3, tropical_override=override)


def test_advanced_jyotish_requires_moon_for_vimshottari():
    with pytest.raises(ValueError, match="include Moon"):
        calculate_advanced_jyotish(
            BIRTH, 26.4, 80.3, tropical_override={"Sun": 280.0}
        )


@pytest.mark.parametrize("ascendant", [True, float("nan"), float("inf"), "15", None])
def test_advanced_jyotish_rejects_invalid_sidereal_ascendant(ascendant):
    if ascendant is None:
        return
    with pytest.raises(ValueError):
        calculate_advanced_jyotish(
            BIRTH, 26.4, 80.3, tropical_override={"Moon": 100.0},
            ascendant_sidereal_override=ascendant,
        )


def test_advanced_jyotish_accepts_valid_minimal_moon_override():
    result = calculate_advanced_jyotish(
        BIRTH, 26.4, 80.3, tropical_override={"Moon": 100.0},
        ascendant_sidereal_override=15.0,
    )
    assert result["lagna_sidereal_longitude_degrees"] == 15.0
    assert result["vimshottari"]["birth_nakshatra"]
