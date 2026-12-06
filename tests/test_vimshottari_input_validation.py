"""Input contract tests for Vimshottari birth calculations."""
from datetime import datetime, timezone

import pytest

from advanced_jyotish import calculate_vimshottari


BIRTH = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)


@pytest.mark.parametrize("bad_moon", [float("nan"), float("inf"), float("-inf"), True, "120.0", None])
def test_vimshottari_rejects_non_finite_or_non_numeric_moon(bad_moon):
    with pytest.raises(ValueError, match="finite number"):
        calculate_vimshottari(BIRTH, bad_moon)


def test_vimshottari_rejects_naive_birth_datetime():
    with pytest.raises(ValueError, match="timezone-aware"):
        calculate_vimshottari(datetime(1982, 1, 1, 0, 30), 120.0)


@pytest.mark.parametrize("moon", [-720.0, 0.0, 120.5, 359.999999, 720.0])
def test_vimshottari_accepts_finite_longitudes_and_normalizes(moon):
    result = calculate_vimshottari(BIRTH, moon)
    assert result["birth_nakshatra"]
    assert len(result["mahadasha_periods"]) == 9
