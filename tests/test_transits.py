"""Tests for Gochar positions, natal whole-sign house overlays and bounded ranges."""
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from advanced_jyotish import calculate_graha_gochar, calculate_transit_range
from vedic_calc import tropical_longitudes


def test_gochar_returns_seven_planets_and_mean_nodes_with_natal_house_overlays():
    moment = datetime(2026, 12, 9, 12, 0, tzinfo=ZoneInfo("Asia/Kolkata"))
    result = calculate_graha_gochar(
        moment,
        tropical_longitudes(moment),
        natal_lagna_sidereal_longitude=0.0,
        natal_moon_sidereal_longitude=180.0,
    )
    assert {"Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Rahu", "Ketu"} <= set(result["transits"])
    for transit in result["transits"].values():
        assert 1 <= transit["house_from_natal_lagna_whole_sign"] <= 12
        assert 1 <= transit["house_from_natal_moon_whole_sign"] <= 12
        assert transit["motion_status"] == "not_calculated_without_longitude_velocity"


def test_transit_range_includes_start_and_exact_end_snapshots():
    start = datetime(2026, 12, 9, 0, 0, tzinfo=ZoneInfo("Asia/Kolkata"))
    end = datetime(2026, 12, 11, 0, 0, tzinfo=ZoneInfo("Asia/Kolkata"))
    result = calculate_transit_range(start, end, step_days=1)
    assert result["snapshot_count"] == 3
    assert result["snapshots"][0]["moment_local"].startswith("2026-12-09")
    assert result["snapshots"][-1]["moment_local"].startswith("2026-12-11")


def test_transit_range_rejects_naive_or_reversed_ranges_and_invalid_steps():
    start = datetime(2026, 12, 9, 0, 0, tzinfo=ZoneInfo("UTC"))
    with pytest.raises(ValueError, match="timezone-aware"):
        calculate_transit_range(datetime(2026, 12, 9), start)
    with pytest.raises(ValueError, match="at or after"):
        calculate_transit_range(start, start.replace(day=8))
    with pytest.raises(ValueError, match="step_days"):
        calculate_transit_range(start, start, step_days=True)
