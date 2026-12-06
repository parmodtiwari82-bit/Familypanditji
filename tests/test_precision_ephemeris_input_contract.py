"""Input-contract tests for optional JPL ephemeris helpers.

These checks run without downloading or bundling a DE440s kernel. They do not
validate the astronomical accuracy of Skyfield or the Vedic conversion layer.
"""
from datetime import datetime, timezone

import pytest

from precision_ephemeris import (
    calculate_panchang_limb_transitions,
    calculate_sunrise_sunset,
    calculate_tropical_ascendant,
    calculate_tropical_longitudes,
)


@pytest.mark.parametrize("calculator,args", [
    (calculate_tropical_longitudes, (datetime(2000, 1, 1), "missing.bsp")),
    (calculate_tropical_ascendant, (datetime(2000, 1, 1), 26.45, 80.33, "missing.bsp")),
    (calculate_sunrise_sunset, (datetime(2000, 1, 1), 26.45, 80.33, "missing.bsp")),
    (calculate_panchang_limb_transitions, (datetime(2000, 1, 1), "missing.bsp")),
])
def test_ephemeris_helpers_reject_naive_datetimes_before_file_access(calculator, args):
    with pytest.raises(ValueError, match="timezone-aware"):
        calculator(*args)


@pytest.mark.parametrize("latitude,longitude", [
    (91, 80.33),
    (-91, 80.33),
    (26.45, 181),
    (26.45, -181),
])
def test_sunrise_sunset_rejects_out_of_range_coordinates(latitude, longitude):
    moment = datetime(2000, 1, 1, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="latitude/longitude"):
        calculate_sunrise_sunset(moment, latitude, longitude, "missing.bsp")


def test_panchang_transition_rejects_invalid_search_horizon_before_file_access():
    moment = datetime(2000, 1, 1, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="max_hours"):
        calculate_panchang_limb_transitions(moment, "missing.bsp", max_hours=0)


def test_ephemeris_longitudes_reject_date_outside_documented_coverage():
    moment = datetime(1848, 12, 31, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="1849 through 2150"):
        calculate_tropical_longitudes(moment, "missing.bsp")


@pytest.mark.parametrize("latitude,longitude", [
    (91, 80.33),
    (-91, 80.33),
    (26.45, 181),
    (26.45, -181),
])
def test_tropical_ascendant_rejects_out_of_range_coordinates(latitude, longitude):
    moment = datetime(2000, 1, 1, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="latitude/longitude"):
        calculate_tropical_ascendant(moment, latitude, longitude, "missing.bsp")


@pytest.mark.parametrize("calculator,args", [
    (calculate_tropical_ascendant, (26.45, 80.33)),
    (calculate_sunrise_sunset, (26.45, 80.33)),
    (calculate_panchang_limb_transitions, ()),
])
def test_ephemeris_helpers_reject_dates_outside_documented_coverage(calculator, args):
    moment = datetime(2151, 1, 1, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="1849 through 2150"):
        calculator(moment, *args, "missing.bsp")


@pytest.mark.parametrize("calculator,args", [
    (calculate_tropical_longitudes, ()),
    (calculate_tropical_ascendant, (26.45, 80.33)),
    (calculate_sunrise_sunset, (26.45, 80.33)),
    (calculate_panchang_limb_transitions, ()),
])
def test_ephemeris_helpers_report_missing_kernel_before_optional_dependency_import(
    calculator, args, tmp_path
):
    moment = datetime(2000, 1, 1, tzinfo=timezone.utc)
    missing_kernel = tmp_path / "not-installed-de440s.bsp"
    with pytest.raises(FileNotFoundError, match="JPL ephemeris file not found"):
        calculator(moment, *args, missing_kernel)
