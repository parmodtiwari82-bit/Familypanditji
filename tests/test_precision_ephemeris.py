from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import pytest

from precision_ephemeris import (
    calculate_tropical_longitudes,
    mean_node_longitudes,
    to_sidereal_longitudes,
    BODY_KEYS,
)


def test_mean_lunar_nodes_are_opposite_and_normalized():
    rahu, ketu = mean_node_longitudes(datetime(2026, 11, 21, tzinfo=timezone.utc))
    assert 0 <= rahu < 360
    assert 0 <= ketu < 360
    assert abs(((ketu - rahu) % 360) - 180) < 1e-9


def test_sidereal_conversion_applies_same_ayanamsa_and_adds_mean_nodes():
    moment = datetime(2026, 11, 21, tzinfo=timezone.utc)
    tropical = {"Sun": 240.0, "Moon": 120.0}
    result = to_sidereal_longitudes(tropical, moment)
    assert set(result) == {"Sun", "Moon", "Rahu", "Ketu"}
    assert abs(((result["Ketu"] - result["Rahu"]) % 360) - 180) < 1e-9
    assert all(0 <= value < 360 for value in result.values())


def test_ephemeris_rejects_naive_datetime_before_loading_file(tmp_path):
    with pytest.raises(ValueError, match="timezone-aware"):
        calculate_tropical_longitudes(datetime(2026, 11, 21), tmp_path / "de440s.bsp")


def test_ephemeris_rejects_dates_outside_de440s_range(tmp_path):
    with pytest.raises(ValueError, match="1849 through 2150"):
        calculate_tropical_longitudes(
            datetime(1700, 1, 1, tzinfo=timezone.utc), tmp_path / "missing.bsp"
        )


def test_ephemeris_requires_explicit_local_file(tmp_path):
    with pytest.raises(FileNotFoundError, match="JPL ephemeris file not found"):
        calculate_tropical_longitudes(
            datetime(2026, 11, 21, tzinfo=timezone.utc), tmp_path / "missing.bsp"
        )


@pytest.mark.parametrize(
    ("local_date", "expected_hours"),
    [("2026-03-08", 23), ("2026-11-01", 25)],
)
def test_local_civil_day_utc_bounds_respect_dst_length(local_date, expected_hours):
    from datetime import timedelta
    from precision_ephemeris import _local_civil_day_utc_bounds

    moment = datetime.fromisoformat(local_date + "T12:00:00").replace(
        tzinfo=ZoneInfo("America/New_York")
    )
    start_utc, end_utc = _local_civil_day_utc_bounds(moment)
    assert start_utc.tzinfo == timezone.utc
    assert end_utc.tzinfo == timezone.utc
    assert end_utc - start_utc == timedelta(hours=expected_hours)


def test_local_civil_day_utc_bounds_are_local_midnights_in_india():
    from precision_ephemeris import _local_civil_day_utc_bounds

    moment = datetime(2026, 12, 3, 15, 45, tzinfo=ZoneInfo("Asia/Kolkata"))
    start_utc, end_utc = _local_civil_day_utc_bounds(moment)

    assert start_utc.astimezone(moment.tzinfo).isoformat() == "2026-12-03T00:00:00+05:30"
    assert end_utc.astimezone(moment.tzinfo).isoformat() == "2026-12-04T00:00:00+05:30"


@pytest.mark.parametrize(
    ("local_date", "expected_start", "expected_end"),
    [
        ("2026-03-08", "2026-03-08T00:00:00-05:00", "2026-03-09T00:00:00-04:00"),
        ("2026-11-01", "2026-11-01T00:00:00-04:00", "2026-11-02T00:00:00-05:00"),
    ],
)
def test_local_civil_day_utc_bounds_preserve_midnight_across_dst(
    local_date, expected_start, expected_end
):
    from precision_ephemeris import _local_civil_day_utc_bounds

    zone = ZoneInfo("America/New_York")
    moment = datetime.fromisoformat(local_date + "T12:00:00").replace(tzinfo=zone)
    start_utc, end_utc = _local_civil_day_utc_bounds(moment)

    assert start_utc.astimezone(zone).isoformat() == expected_start
    assert end_utc.astimezone(zone).isoformat() == expected_end


def test_local_civil_day_utc_bounds_reject_naive_datetime():
    from precision_ephemeris import _local_civil_day_utc_bounds

    with pytest.raises(ValueError, match="moment must be timezone-aware"):
        _local_civil_day_utc_bounds(datetime(2026, 12, 3, 12, 0))


def test_local_civil_day_utc_bounds_reject_timezone_without_offset():
    from datetime import tzinfo
    from precision_ephemeris import _local_civil_day_utc_bounds

    class NoOffsetTimezone(tzinfo):
        def utcoffset(self, _dt):
            return None

    moment = datetime(2026, 12, 3, 12, 0, tzinfo=NoOffsetTimezone())
    with pytest.raises(ValueError, match="moment must be timezone-aware"):
        _local_civil_day_utc_bounds(moment)


def test_sunrise_sunset_empty_events_represent_polar_day_or_night():
    from precision_ephemeris import _format_sunrise_sunset_events

    assert _format_sunrise_sunset_events([], [], timezone.utc) == {
        "sunrise": None,
        "sunset": None,
    }


def test_sunrise_sunset_event_formatter_rejects_mismatched_arrays():
    from precision_ephemeris import _format_sunrise_sunset_events

    with pytest.raises(ValueError, match="equal lengths"):
        _format_sunrise_sunset_events([object()], [], timezone.utc)


def test_sunrise_sunset_event_formatter_converts_to_local_timezone():
    from precision_ephemeris import _format_sunrise_sunset_events

    class FakeSkyfieldTime:
        def utc_datetime(self):
            return datetime(2026, 11, 21, 6, 0, tzinfo=timezone.utc)

    result = _format_sunrise_sunset_events(
        [FakeSkyfieldTime(), FakeSkyfieldTime()],
        [True, False],
        ZoneInfo("Asia/Kolkata"),
    )
    assert result["sunrise"] == "2026-11-21T11:30:00+05:30"
    assert result["sunset"] == "2026-11-21T11:30:00+05:30"


def test_jpl_sunrise_requires_timezone_aware_datetime(tmp_path):
    from precision_ephemeris import calculate_sunrise_sunset
    with pytest.raises(ValueError, match="timezone-aware"):
        calculate_sunrise_sunset(datetime(2026, 11, 21, 12, 0), 26.45, 80.33, tmp_path / "missing.bsp")


def test_jpl_sunrise_rejects_invalid_coordinates(tmp_path):
    from precision_ephemeris import calculate_sunrise_sunset
    with pytest.raises(ValueError, match="latitude|longitude"):
        calculate_sunrise_sunset(datetime(2026, 11, 21, 12, 0, tzinfo=timezone.utc), 91, 80.33, tmp_path / "missing.bsp")


@pytest.mark.parametrize(
    ("latitude", "longitude"),
    [
        (True, 80.33),
        (26.45, False),
        (float("nan"), 80.33),
        (26.45, float("inf")),
        ("26.45", 80.33),
        (26.45, None),
    ],
)
def test_jpl_sunrise_rejects_non_numeric_or_non_finite_coordinates(
    tmp_path, latitude, longitude
):
    from precision_ephemeris import calculate_sunrise_sunset

    with pytest.raises(ValueError, match="latitude|longitude"):
        calculate_sunrise_sunset(
            datetime(2026, 11, 21, 12, 0, tzinfo=timezone.utc),
            latitude,
            longitude,
            tmp_path / "missing.bsp",
        )


def test_jpl_sunrise_enforces_de440s_date_range(tmp_path):
    from precision_ephemeris import calculate_sunrise_sunset
    with pytest.raises(ValueError, match="1849 through 2150"):
        calculate_sunrise_sunset(datetime(1800, 1, 1, tzinfo=timezone.utc), 26.45, 80.33, tmp_path / "missing.bsp")


def test_jpl_sunrise_requires_local_ephemeris_file(tmp_path):
    from precision_ephemeris import calculate_sunrise_sunset
    with pytest.raises(FileNotFoundError, match="JPL ephemeris file not found"):
        calculate_sunrise_sunset(datetime(2026, 11, 21, 12, 0, tzinfo=timezone.utc), 26.45, 80.33, tmp_path / "missing.bsp")


def test_jpl_panchang_transitions_require_timezone_aware_datetime(tmp_path):
    from precision_ephemeris import calculate_panchang_limb_transitions
    with pytest.raises(ValueError, match="timezone-aware"):
        calculate_panchang_limb_transitions(datetime(2026, 11, 21), tmp_path / "missing.bsp")


def test_jpl_panchang_transitions_enforce_supported_date_range(tmp_path):
    from precision_ephemeris import calculate_panchang_limb_transitions
    with pytest.raises(ValueError, match="1849 through 2150"):
        calculate_panchang_limb_transitions(datetime(1700, 1, 1, tzinfo=timezone.utc), tmp_path / "missing.bsp")


def test_jpl_panchang_transitions_require_local_ephemeris_file(tmp_path):
    from precision_ephemeris import calculate_panchang_limb_transitions
    with pytest.raises(FileNotFoundError, match="JPL ephemeris file not found"):
        calculate_panchang_limb_transitions(datetime(2026, 11, 21, tzinfo=timezone.utc), tmp_path / "missing.bsp")


@pytest.mark.parametrize("invalid_horizon", [0, 97, True, 1.5, "24"])
def test_jpl_panchang_transitions_validate_scan_horizon(tmp_path, invalid_horizon):
    from precision_ephemeris import calculate_panchang_limb_transitions

    with pytest.raises(ValueError, match="max_hours"):
        calculate_panchang_limb_transitions(
            datetime(2026, 11, 21, tzinfo=timezone.utc),
            tmp_path / "missing.bsp",
            max_hours=invalid_horizon,
        )


def test_jpl_ascendant_requires_timezone_aware_datetime(tmp_path):
    from precision_ephemeris import calculate_tropical_ascendant
    with pytest.raises(ValueError, match="timezone-aware"):
        calculate_tropical_ascendant(datetime(2026, 11, 21), 26.45, 80.33, tmp_path / "missing.bsp")


def test_jpl_ascendant_rejects_invalid_coordinates(tmp_path):
    from precision_ephemeris import calculate_tropical_ascendant
    with pytest.raises(ValueError, match="latitude|longitude"):
        calculate_tropical_ascendant(datetime(2026, 11, 21, tzinfo=timezone.utc), 91, 80.33, tmp_path / "missing.bsp")


@pytest.mark.parametrize(
    ("latitude", "longitude"),
    [
        (True, 80.33),
        (26.45, False),
        (float("nan"), 80.33),
        (26.45, float("inf")),
        ("26.45", 80.33),
        (26.45, None),
    ],
)
def test_jpl_ascendant_rejects_non_numeric_or_non_finite_coordinates(
    tmp_path, latitude, longitude
):
    from precision_ephemeris import calculate_tropical_ascendant

    with pytest.raises(ValueError, match="latitude|longitude"):
        calculate_tropical_ascendant(
            datetime(2026, 11, 21, tzinfo=timezone.utc),
            latitude, longitude, tmp_path / "missing.bsp"
        )


def test_jpl_ascendant_enforces_de440s_date_range(tmp_path):
    from precision_ephemeris import calculate_tropical_ascendant
    with pytest.raises(ValueError, match="1849 through 2150"):
        calculate_tropical_ascendant(datetime(1700, 1, 1, tzinfo=timezone.utc), 26.45, 80.33, tmp_path / "missing.bsp")


def test_jpl_ascendant_requires_local_ephemeris_file(tmp_path):
    from precision_ephemeris import calculate_tropical_ascendant
    with pytest.raises(FileNotFoundError, match="JPL ephemeris file not found"):
        calculate_tropical_ascendant(datetime(2026, 11, 21, tzinfo=timezone.utc), 26.45, 80.33, tmp_path / "missing.bsp")


def test_de440s_body_targets_use_supported_kernel_names():
    assert BODY_KEYS["Mars"] == "mars barycenter"
    assert BODY_KEYS["Jupiter"] == "jupiter barycenter"
    assert BODY_KEYS["Saturn"] == "saturn barycenter"


def test_independent_transition_search_finds_each_limb_at_its_own_boundary():
    from datetime import timedelta
    from precision_ephemeris import _find_first_index_transition

    start = datetime(2026, 11, 21, tzinfo=timezone.utc)
    end = start + timedelta(hours=2)

    # Simulate four limbs changing at distinct instants. The helper must not
    # reuse another limb's left bracket or shift a boundary to the scan step.
    offsets = {"tithi": 17, "nakshatra": 31, "yoga": 43, "karana": 59}
    for _limb, minute in offsets.items():
        boundary = start + timedelta(minutes=minute)
        found = _find_first_index_transition(
            start, end, 0,
            lambda probe, boundary=boundary: 0 if probe < boundary else 1,
        )
        assert found is not None
        assert abs((found - boundary).total_seconds()) <= 1


def test_transition_search_returns_none_when_no_boundary_occurs():
    from datetime import timedelta
    from precision_ephemeris import _find_first_index_transition

    start = datetime(2026, 11, 21, tzinfo=timezone.utc)
    found = _find_first_index_transition(
        start, start + timedelta(hours=1), 3, lambda _probe: 3
    )
    assert found is None


def test_transition_search_checks_final_partial_step_before_horizon():
    from datetime import timedelta
    from precision_ephemeris import _find_first_index_transition

    start = datetime(2026, 11, 21, tzinfo=timezone.utc)
    boundary = start + timedelta(minutes=13)
    end = start + timedelta(minutes=13, seconds=20)
    found = _find_first_index_transition(
        start, end, 0,
        lambda probe: 0 if probe < boundary else 1,
        step=timedelta(minutes=10),
    )
    assert found is not None
    assert abs((found - boundary).total_seconds()) <= 1


def test_transition_search_requires_timezone_aware_end():
    from datetime import timedelta
    from precision_ephemeris import _find_first_index_transition

    start = datetime(2026, 11, 21, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="end_utc must be timezone-aware"):
        _find_first_index_transition(
            start, datetime(2026, 11, 21, 1), 0, lambda _probe: 0
        )


@pytest.mark.parametrize("invalid_step", [None, 0, -1, 1.5, "10 minutes"])
def test_transition_search_rejects_non_timedelta_or_nonpositive_step(invalid_step):
    from datetime import timedelta
    from precision_ephemeris import _find_first_index_transition

    start = datetime(2026, 11, 21, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="step must be a positive timedelta"):
        _find_first_index_transition(
            start, start + timedelta(hours=1), 0, lambda _probe: 0,
            step=invalid_step,
        )


def test_transition_search_rejects_invalid_interval():
    from datetime import timedelta
    from precision_ephemeris import _find_first_index_transition

    start = datetime(2026, 11, 21, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="transition search interval must be positive"):
        _find_first_index_transition(start, start, 0, lambda _probe: 0)


def test_de440s_positions_match_independent_daily_ephemeris_reference():
    """Compare JPL DE440s output with published Swiss Ephemeris daily positions.

    Reference: https://astralatlas.org/graphic-ephemeris
    Geocentric apparent tropical longitudes, 2026-12-04 00:00 UTC,
    rounded to 0.01 degree. This is a cross-ephemeris regression check,
    not a certification of every date or the Vedic conventions layered on top.
    """
    from pathlib import Path
    from precision_ephemeris import calculate_tropical_longitudes

    kernel = Path(__file__).resolve().parents[1] / "backend" / "data" / "ephemeris" / "de440s.bsp"
    if not kernel.is_file():
        pytest.skip("CI/local DE440s kernel is not installed")

    moment = datetime(2026, 12, 4, 0, 0, tzinfo=timezone.utc)
    expected = {
        "Sun": 251.83,
        "Moon": 194.98,
        "Mercury": 236.46,
        "Venus": 209.78,
        "Mars": 153.02,
        "Jupiter": 146.89,
        "Saturn": 7.98,
    }
    actual = calculate_tropical_longitudes(moment, kernel)

    assert set(actual) == set(expected)
    for body, reference_degrees in expected.items():
        # Allow for reference rounding and small implementation/frame differences.
        difference = abs((actual[body] - reference_degrees + 180.0) % 360.0 - 180.0)
        assert difference < 0.15, (
            f"{body} longitude differs from independent reference: "
            f"actual={actual[body]:.5f}, reference={reference_degrees:.2f}, "
            f"difference={difference:.5f} degrees"
        )


@pytest.mark.parametrize("moment", [
    datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc),
    datetime(2026, 12, 4, 12, 0, tzinfo=ZoneInfo("Asia/Kolkata")),
    datetime(2050, 6, 15, 23, 59, tzinfo=ZoneInfo("America/New_York")),
])
def test_mean_nodes_match_between_low_precision_and_jpl_paths(moment):
    from vedic_calc import mean_node_longitudes as low_precision_mean_node_longitudes

    assert mean_node_longitudes(moment) == low_precision_mean_node_longitudes(moment)


def test_jpl_mean_node_calculation_rejects_naive_datetime():
    with pytest.raises(ValueError, match="timezone-aware"):
        mean_node_longitudes(datetime(2026, 12, 4, 12, 0))


def test_low_precision_mean_node_keeps_legacy_naive_local_time_compatibility():
    from vedic_calc import mean_node_longitudes as low_precision_mean_node_longitudes

    rahu, ketu = low_precision_mean_node_longitudes(datetime(2026, 12, 4, 12, 0))
    assert 0 <= rahu < 360
    assert abs(((ketu - rahu) % 360) - 180) < 1e-9


def test_jpl_ascendant_uses_utc_instant_greenwich_sidereal_time_and_longitude(tmp_path, monkeypatch):
    import sys
    import types
    from math import atan2, cos, degrees, radians, sin, tan
    from precision_ephemeris import calculate_tropical_ascendant
    from vedic_calc import jd

    observed = {}
    class FakeInstant:
        gast = 5.0

    class FakeTimescale:
        def from_datetime(self, value):
            observed["utc"] = value
            return FakeInstant()

    class FakeKernel:
        def close(self):
            observed["closed"] = True

    fake_api = types.ModuleType("skyfield.api")
    fake_api.load = types.SimpleNamespace(timescale=lambda builtin=True: FakeTimescale())
    fake_api.load_file = lambda path: FakeKernel()
    fake_package = types.ModuleType("skyfield")
    fake_package.api = fake_api
    monkeypatch.setitem(sys.modules, "skyfield", fake_package)
    monkeypatch.setitem(sys.modules, "skyfield.api", fake_api)

    ephemeris = tmp_path / "de440s.bsp"
    ephemeris.touch()
    local_moment = datetime(2026, 12, 4, 18, 0, tzinfo=ZoneInfo("Asia/Kolkata"))
    latitude, longitude = 26.45, 80.33
    actual = calculate_tropical_ascendant(local_moment, latitude, longitude, ephemeris)

    centuries = (jd(local_moment) - 2451545.0) / 36525.0
    obliquity = radians(23.439291 - 0.0130042 * centuries)
    local_sidereal = radians((5.0 * 15.0 + longitude) % 360.0)
    expected = degrees(atan2(
        -cos(local_sidereal),
        sin(local_sidereal) * cos(obliquity)
        + tan(radians(latitude)) * sin(obliquity),
    )) % 360.0

    assert observed["utc"] == local_moment.astimezone(timezone.utc)
    assert actual == pytest.approx(expected, abs=1e-10)
    assert observed["closed"] is True



@pytest.mark.parametrize(
    ("moment", "latitude", "longitude", "gast_hours"),
    [
        (datetime(1982, 1, 1, 0, 30, tzinfo=ZoneInfo("Asia/Kolkata")), 26.45, 80.33, 6.25),
        (datetime(2026, 12, 4, 18, 0, tzinfo=ZoneInfo("Asia/Kolkata")), 26.45, 80.33, 5.0),
        (datetime(2050, 6, 15, 23, 59, tzinfo=ZoneInfo("America/New_York")), 40.71, -74.01, 11.75),
        (datetime(2040, 3, 20, 9, 15, tzinfo=ZoneInfo("Australia/Sydney")), -33.87, 151.21, 22.5),
    ],
)
def test_jpl_ascendant_regression_across_dates_and_locations(
    tmp_path, monkeypatch, moment, latitude, longitude, gast_hours
):
    """Exercise UTC conversion, longitude and latitude at varied dates/locations.

    Fake Skyfield time values isolate the coordinate/time plumbing; this is not
    an independent astronomical golden-value test.
    """
    import sys
    import types
    from math import atan2, cos, degrees, radians, sin, tan
    from precision_ephemeris import calculate_tropical_ascendant
    from vedic_calc import jd

    observed = {}

    class FakeInstant:
        gast = gast_hours

    class FakeTimescale:
        def from_datetime(self, value):
            observed["utc"] = value
            return FakeInstant()

    class FakeKernel:
        def close(self):
            observed["closed"] = True

    fake_api = types.ModuleType("skyfield.api")
    fake_api.load = types.SimpleNamespace(timescale=lambda builtin=True: FakeTimescale())
    fake_api.load_file = lambda _path: FakeKernel()
    fake_package = types.ModuleType("skyfield")
    fake_package.api = fake_api
    monkeypatch.setitem(sys.modules, "skyfield", fake_package)
    monkeypatch.setitem(sys.modules, "skyfield.api", fake_api)

    ephemeris = tmp_path / "de440s.bsp"
    ephemeris.touch()
    actual = calculate_tropical_ascendant(moment, latitude, longitude, ephemeris)

    centuries = (jd(moment) - 2451545.0) / 36525.0
    obliquity = radians(23.439291 - 0.0130042 * centuries)
    local_sidereal = radians((gast_hours * 15.0 + longitude) % 360.0)
    expected = degrees(atan2(
        -cos(local_sidereal),
        sin(local_sidereal) * cos(obliquity)
        + tan(radians(latitude)) * sin(obliquity),
    )) % 360.0

    assert observed["utc"] == moment.astimezone(timezone.utc)
    assert actual == pytest.approx(expected, abs=1e-10)
    assert 0.0 <= actual < 360.0
    assert observed["closed"] is True



def test_jpl_ascendant_is_invariant_to_timezone_representation_of_same_instant(
    tmp_path, monkeypatch
):
    """The same UTC instant must produce the same ascendant in any local zone."""
    import sys
    import types
    from precision_ephemeris import calculate_tropical_ascendant

    class FakeInstant:
        gast = 13.125

    class FakeTimescale:
        def from_datetime(self, _value):
            return FakeInstant()

    class FakeKernel:
        def close(self):
            pass

    fake_api = types.ModuleType("skyfield.api")
    fake_api.load = types.SimpleNamespace(timescale=lambda builtin=True: FakeTimescale())
    fake_api.load_file = lambda _path: FakeKernel()
    fake_package = types.ModuleType("skyfield")
    fake_package.api = fake_api
    monkeypatch.setitem(sys.modules, "skyfield", fake_package)
    monkeypatch.setitem(sys.modules, "skyfield.api", fake_api)

    ephemeris = tmp_path / "de440s.bsp"
    ephemeris.touch()
    utc_moment = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)
    india_moment = utc_moment.astimezone(ZoneInfo("Asia/Kolkata"))
    new_york_moment = utc_moment.astimezone(ZoneInfo("America/New_York"))

    values = [
        calculate_tropical_ascendant(moment, 26.45, 80.33, ephemeris)
        for moment in (utc_moment, india_moment, new_york_moment)
    ]

    assert values[0] == pytest.approx(values[1], abs=1e-10)
    assert values[0] == pytest.approx(values[2], abs=1e-10)



def test_de440s_positions_match_independent_1982_swiss_ephemeris_reference():
    """Cross-check a second epoch against Astrodienst's Swiss Ephemeris table.

    Source: https://www.astro.com/swisseph/ae/1900/ae_1982.pdf
    January 1, 1982, 00:00 UT, geocentric tropical positions. The published
    table is based on Swiss Ephemeris/JPL DE441; this is a DE440s regression
    comparison, not certification of all dates or Vedic conventions.
    """
    from pathlib import Path
    from precision_ephemeris import calculate_tropical_longitudes

    kernel = Path(__file__).resolve().parents[1] / "backend" / "data" / "ephemeris" / "de440s.bsp"
    if not kernel.is_file():
        pytest.skip("CI/local DE440s kernel is not installed")

    moment = datetime(1982, 1, 1, 0, 0, tzinfo=timezone.utc)
    expected = {
        "Sun": 280.24194,       # 10 Capricorn 14'31
        "Moon": 253.30000,      # 13 Sagittarius 18'
        "Mercury": 292.51667,   # 22 Capricorn 31'
        "Venus": 278.90000,     # 8 Capricorn 54'
        "Mars": 187.05000,      # 7 Libra 03'
        "Jupiter": 216.06667,   # 6 Scorpio 04'
        "Saturn": 201.45000,    # 21 Libra 27'
    }
    actual = calculate_tropical_longitudes(moment, kernel)

    assert set(actual) == set(expected)
    for body, reference_degrees in expected.items():
        difference = abs((actual[body] - reference_degrees + 180.0) % 360.0 - 180.0)
        assert difference < 0.15, (
            f"{body} longitude differs from 1982 independent reference: "
            f"actual={actual[body]:.5f}, reference={reference_degrees:.5f}, "
            f"difference={difference:.5f} degrees"
        )
