"""Direct input-contract regression tests for Vimshottari calculations."""
from datetime import datetime, timezone

import pytest

from advanced_jyotish import calculate_vimshottari


@pytest.mark.parametrize("moon", [float("nan"), float("inf"), float("-inf"), True, "120.5", None])
def test_vimshottari_rejects_invalid_moon_longitude(moon):
    birth = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="longitude must be a finite number"):
        calculate_vimshottari(birth, moon)


def test_vimshottari_accepts_naive_datetime_for_internal_date_arithmetic():
    # API input is timezone-validated before reaching this pure date calculator.
    result = calculate_vimshottari(datetime(1982, 1, 1, 0, 30), 120.5)
    assert result["birth_nakshatra"]


@pytest.mark.parametrize("moon", [0.0, 360.0, 720.0])
def test_vimshottari_normalizes_wrapped_moon_longitudes(moon):
    birth = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)
    result = calculate_vimshottari(birth, moon)
    assert result["birth_nakshatra"] == "अश्विनी"
    assert result["birth_nakshatra_lord"] == "Ketu"
    assert result["mahadasha_periods"][0]["active_at_birth"] is True
