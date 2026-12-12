from datetime import datetime

import pytest

from advanced_jyotish import calculate_vimshottari


@pytest.mark.parametrize("longitude", [float("nan"), float("inf"), -float("inf"), True, "12.5"])
def test_vimshottari_rejects_non_finite_or_non_numeric_moon_longitude(longitude):
    with pytest.raises(ValueError, match="longitude must be a finite number"):
        calculate_vimshottari(datetime(2000, 1, 1), longitude)


def test_vimshottari_rejects_non_datetime_birth_value():
    with pytest.raises(ValueError, match="local_birth must be a datetime"):
        calculate_vimshottari("2000-01-01", 120.0)


def test_vimshottari_accepts_valid_moon_longitude_and_birth_datetime():
    result = calculate_vimshottari(datetime(2000, 1, 1), 120.0)
    assert result["birth_nakshatra"]
    assert len(result["mahadasha_periods"]) == 9
