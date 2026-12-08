from datetime import datetime, timedelta, timezone

import pytest

from vedic_calc import (calculate_kundli, jd, ayanamsa_lahiri_approx,
                        NAKSHATRAS, nakshatra_index, nakshatra_name,
                        nakshatra_pada, parse_local_datetime,
                        tropical_longitudes as low_precision_tropical_longitudes)

from precision_ephemeris import (
    calculate_tropical_longitudes,
    ascendant_from_local_sidereal_time,
    midheaven_from_local_sidereal_time,
    signed_angular_difference,
    longitude_motion_state,
    mean_node_longitudes,
    to_sidereal_longitudes,
    BODY_KEYS,
)


@pytest.mark.parametrize(
    "start,end,expected",
    [(359.0, 1.0, 2.0), (1.0, 359.0, -2.0), (10.0, 15.5, 5.5),
     (15.5, 10.0, -5.5), (0.0, 180.0, -180.0)],
)
def test_signed_angular_difference_handles_wraparound(start, end, expected):
    assert signed_angular_difference(end, start) == pytest.approx(expected)


@pytest.mark.parametrize(
    "speed,state",
    [(0.25, "direct"), (0.0, "stationary"), (0.00005, "stationary"),
     (-0.00005, "stationary"), (-0.25, "retrograde")],
)
def test_longitude_motion_state_classification(speed, state):
    assert longitude_motion_state(speed) == state


@pytest.mark.parametrize("bad_speed", [float("nan"), float("inf"), True, "0.2"])
def test_longitude_motion_state_rejects_invalid_speed(bad_speed):
    with pytest.raises(ValueError, match="finite number"):
        longitude_motion_state(bad_speed)


def test_local_datetime_accepts_unambiguous_utc_birth_time():
    result = parse_local_datetime("1982-01-01", "00:30", "Asia/Kolkata")
    assert result.isoformat() == "1982-01-01T00:30:00+05:30"


def test_local_datetime_rejects_nonexistent_dst_wall_time():
    with pytest.raises(ValueError, match="does not exist"):
        parse_local_datetime("2024-03-10", "02:30", "America/New_York")


def test_local_datetime_rejects_ambiguous_dst_wall_time():
    with pytest.raises(ValueError, match="ambiguous"):
        parse_local_datetime("2024-11-03", "01:30", "America/New_York")


def test_local_datetime_rejects_clock_with_embedded_utc_offset():
    with pytest.raises(ValueError, match="valid ISO date"):
        parse_local_datetime("2024-01-01", "12:30+05:30", "Asia/Kolkata")


def test_mean_lunar_nodes_are_opposite_and_normalized():
    rahu, ketu = mean_node_longitudes(datetime(2026, 11, 21, tzinfo=timezone.utc))
    assert 0 <= rahu < 360
    assert 0 <= ketu < 360
    assert abs(((ketu - rahu) % 360) - 180) < 1e-9


def test_low_precision_engine_uses_shared_mean_node_epoch_and_rate():
    moment = datetime(2026, 11, 21, tzinfo=timezone.utc)
    longitudes = low_precision_tropical_longitudes(moment)
    expected_rahu, expected_ketu = mean_node_longitudes(moment)
    assert longitudes["Rahu"] == pytest.approx(expected_rahu, abs=1e-10)
    assert longitudes["Ketu"] == pytest.approx(expected_ketu, abs=1e-10)


def test_sidereal_conversion_applies_same_ayanamsa_and_adds_mean_nodes():
    moment = datetime(2026, 11, 21, tzinfo=timezone.utc)
    tropical = {"Sun": 240.0, "Moon": 120.0}
    result = to_sidereal_longitudes(tropical, moment)
    assert set(result) == {"Sun", "Moon", "Rahu", "Ketu"}
    assert abs(((result["Ketu"] - result["Rahu"]) % 360) - 180) < 1e-9
    assert all(0 <= value < 360 for value in result.values())


@pytest.mark.parametrize("bad_value", [float("nan"), float("inf"), float("-inf"), True, "120.0", None])
def test_sidereal_conversion_rejects_invalid_tropical_longitudes(bad_value):
    moment = datetime(2026, 11, 21, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="finite number"):
        to_sidereal_longitudes({"Moon": bad_value}, moment)


def test_sidereal_conversion_rejects_empty_or_invalid_mapping():
    moment = datetime(2026, 11, 21, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="non-empty mapping"):
        to_sidereal_longitudes({}, moment)
    with pytest.raises(ValueError, match="body names"):
        to_sidereal_longitudes({"": 120.0}, moment)


def test_sidereal_conversion_rejects_naive_datetime():
    with pytest.raises(ValueError, match="timezone-aware"):
        to_sidereal_longitudes({"Moon": 120.0}, datetime(2026, 11, 21))


@pytest.mark.parametrize("bad_value", [float("nan"), float("inf"), float("-inf"), True, "26.4"])
def test_kundli_rejects_invalid_latitude(bad_value):
    moment = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="latitude"):
        calculate_kundli(moment, bad_value, 80.33)


@pytest.mark.parametrize("bad_value", [float("nan"), float("inf"), float("-inf"), True, "80.3"])
def test_kundli_rejects_invalid_longitude(bad_value):
    moment = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="longitude"):
        calculate_kundli(moment, 26.45, bad_value)


def test_kundli_rejects_naive_birth_datetime():
    with pytest.raises(ValueError, match="timezone-aware"):
        calculate_kundli(datetime(1982, 1, 1, 0, 30), 26.45, 80.33)


def test_kundli_whole_sign_houses_are_complete_and_consistent():
    moment = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)
    chart = calculate_kundli(
        moment, 26.45, 80.33,
        tropical_override={"Sun": 280.0, "Moon": 15.0, "Mars": 210.0},
        ascendant_tropical_override=100.0,
    )
    assert len(chart["houses"]) == 12
    assert [house["number"] for house in chart["houses"]] == list(range(1, 13))
    assert len({house["rashi"] for house in chart["houses"]}) == 12
    assert set(chart["planets"]) == {"Sun", "Moon", "Mars", "Rahu", "Ketu"}
    for name, planet in chart["planets"].items():
        assert 0.0 <= planet["longitude_degrees"] < 360.0
        assert 1 <= planet["house"] <= 12
        assert name in chart["houses"][planet["house"] - 1]["planets"]
    for house in chart["houses"]:
        for name in house["planets"]:
            assert chart["planets"][name]["house"] == house["number"]


def test_kundli_normalizes_wrapped_tropical_and_ascendant_longitudes():
    moment = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)
    normal = calculate_kundli(
        moment, 26.45, 80.33,
        tropical_override={"Sun": 10.0},
        ascendant_tropical_override=20.0,
    )
    wrapped = calculate_kundli(
        moment, 26.45, 80.33,
        tropical_override={"Sun": 370.0},
        ascendant_tropical_override=380.0,
    )
    assert wrapped["lagna"] == normal["lagna"]
    assert wrapped["planets"]["Sun"] == normal["planets"]["Sun"]


@pytest.mark.parametrize("bad_value", [float("nan"), float("inf"), float("-inf"), True, "120.0", None])
def test_kundli_rejects_invalid_planetary_override(bad_value):
    moment = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="finite number"):
        calculate_kundli(moment, 26.45, 80.33, {"Moon": bad_value})


def test_kundli_rejects_empty_planetary_override():
    moment = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="non-empty mapping"):
        calculate_kundli(moment, 26.45, 80.33, {})


def test_kundli_rejects_invalid_tropical_ascendant_override():
    moment = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="ascendant tropical longitude"):
        calculate_kundli(moment, 26.45, 80.33, ascendant_tropical_override=float("nan"))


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


def test_jpl_sunrise_requires_timezone_aware_datetime(tmp_path):
    from precision_ephemeris import calculate_sunrise_sunset
    with pytest.raises(ValueError, match="timezone-aware"):
        calculate_sunrise_sunset(datetime(2026, 11, 21, 12, 0), 26.45, 80.33, tmp_path / "missing.bsp")


def test_jpl_sunrise_rejects_invalid_coordinates(tmp_path):
    from precision_ephemeris import calculate_sunrise_sunset
    with pytest.raises(ValueError, match="latitude"):
        calculate_sunrise_sunset(datetime(2026, 11, 21, 12, 0, tzinfo=timezone.utc), 91, 80.33, tmp_path / "missing.bsp")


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


def test_jpl_panchang_transitions_validate_scan_horizon(tmp_path):
    from precision_ephemeris import calculate_panchang_limb_transitions
    with pytest.raises(ValueError, match="max_hours"):
        calculate_panchang_limb_transitions(datetime(2026, 11, 21, tzinfo=timezone.utc), tmp_path / "missing.bsp", max_hours=0)


@pytest.mark.parametrize("bad_moment", [
    datetime(2026, 11, 21),
    None,
    "2026-11-21T00:00:00Z",
])
def test_jpl_ascendant_requires_timezone_aware_datetime(tmp_path, bad_moment):
    from precision_ephemeris import calculate_tropical_ascendant
    with pytest.raises(ValueError, match="timezone-aware"):
        calculate_tropical_ascendant(bad_moment, 26.45, 80.33, tmp_path / "missing.bsp")


@pytest.mark.parametrize("latitude,longitude", [
    (91, 80.33), (-91, 80.33), (90, 80.33), (-90, 80.33), (26.45, 181), (26.45, -181),
    (True, 80.33), (26.45, False), (float("nan"), 80.33),
    (26.45, float("inf")), ("26.45", 80.33), (26.45, "80.33"),
])
def test_jpl_ascendant_rejects_invalid_coordinates(tmp_path, latitude, longitude):
    from precision_ephemeris import calculate_tropical_ascendant
    with pytest.raises(ValueError):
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


@pytest.mark.parametrize("bad_moment", [None, "2026-11-21T00:00:00Z", datetime(2026, 11, 21)])
def test_jpl_longitudes_reject_invalid_moments_before_file_access(tmp_path, bad_moment):
    with pytest.raises(ValueError, match="timezone-aware datetime"):
        calculate_tropical_longitudes(bad_moment, tmp_path / "missing.bsp")


@pytest.mark.parametrize("bad_datetime", [
    datetime(2000, 1, 1),
    None,
    "2000-01-01T00:00:00Z",
])
def test_julian_date_requires_explicit_timezone_aware_datetime(bad_datetime):
    with pytest.raises(ValueError, match="timezone-aware"):
        jd(bad_datetime)


def test_julian_date_uses_utc_equivalent_instants():
    utc = datetime(2000, 1, 1, 12, 0, tzinfo=timezone.utc)
    india = datetime(2000, 1, 1, 17, 30, tzinfo=timezone(timedelta(hours=5, minutes=30)))
    assert jd(utc) == pytest.approx(2451545.0)
    assert jd(india) == pytest.approx(jd(utc), abs=1e-10)


def test_approximate_lahiri_ayanamsa_is_finite_and_advances_slowly():
    first = datetime(2000, 1, 1, 12, 0, tzinfo=timezone.utc)
    later = datetime(2026, 1, 1, tzinfo=timezone.utc)
    value = ayanamsa_lahiri_approx(first)
    assert value == pytest.approx(23.857092333333, abs=1e-10)
    assert later > first
    assert ayanamsa_lahiri_approx(later) > value
    assert 23.0 < value < 25.0



def test_mean_rahu_ketu_daily_motion_is_retrograde_and_equal():
    from precision_ephemeris import mean_node_longitudes, signed_angular_difference

    start = datetime(2026, 12, 6, tzinfo=timezone.utc)
    end = start + timedelta(days=1)
    rahu_start, ketu_start = mean_node_longitudes(start)
    rahu_end, ketu_end = mean_node_longitudes(end)

    rahu_speed = signed_angular_difference(rahu_end, rahu_start)
    ketu_speed = signed_angular_difference(ketu_end, ketu_start)

    assert rahu_speed == pytest.approx(-0.0529538083, abs=1e-8)
    assert ketu_speed == pytest.approx(rahu_speed, abs=1e-10)

@pytest.mark.parametrize(
    "moment,expected_degrees",
    [
        # Published Swiss Ephemeris Lahiri mean-ayanamsa reference values.
        (datetime(2019, 1, 1, 12, 0, tzinfo=timezone.utc), 24 + 7 / 60 + 21.1353 / 3600),
        (datetime(2020, 1, 1, 12, 0, tzinfo=timezone.utc), 24 + 8 / 60 + 11.3962 / 3600),
    ],
)
def test_approximate_lahiri_matches_published_swiss_ephemeris_mean_reference_values(
    moment, expected_degrees
):
    # Reference values are for 12:00 TT; UTC is within about 70 seconds here,
    # far below the precision of this linear approximation.
    assert ayanamsa_lahiri_approx(moment) == pytest.approx(expected_degrees, abs=0.00002)

@pytest.mark.parametrize(
    "sidereal,latitude,obliquity",
    [(0.0, 0.0, 23.439291), (90.0, 26.45, 23.4),
     (180.0, -33.9, 23.44), (359.9, 51.5, 23.44),
     (720.0, 89.0, 23.44), (-45.0, -89.0, 23.44)],
)
def test_ascendant_spherical_transform_is_finite_and_normalized(
    sidereal, latitude, obliquity
):
    from precision_ephemeris import ascendant_from_local_sidereal_time
    value = ascendant_from_local_sidereal_time(sidereal, latitude, obliquity)
    assert 0.0 <= value < 360.0


def test_ascendant_spherical_transform_is_periodic_in_sidereal_angle():
    from precision_ephemeris import ascendant_from_local_sidereal_time
    first = ascendant_from_local_sidereal_time(123.456, 26.45, 23.439291)
    wrapped = ascendant_from_local_sidereal_time(483.456, 26.45, 23.439291)
    assert wrapped == pytest.approx(first, abs=1e-12)

@pytest.mark.parametrize(
    "sidereal,latitude,obliquity",
    [(17.2, 26.45, 23.439291), (123.456, -33.9, 23.44),
     (278.0, 51.5, 23.44), (359.0, 5.0, 23.44)],
)
def test_ascendant_matches_independent_horizon_vector_intersection(
    sidereal, latitude, obliquity
):
    """Numerically solve the rising ecliptic/horizon intersection in 3D."""
    from math import asin, atan2, cos, pi, radians, sin
    from precision_ephemeris import ascendant_from_local_sidereal_time

    theta, phi, eps = map(radians, (sidereal, latitude, obliquity))

    def altitude_sine(lam):
        # Ecliptic unit vector rotated into equatorial coordinates.
        x = cos(lam)
        y = sin(lam) * cos(eps)
        z = sin(lam) * sin(eps)
        # Dot product with the local zenith vector; zero is the horizon.
        return (
            cos(phi) * cos(theta) * x
            + cos(phi) * sin(theta) * y
            + sin(phi) * z
        )

    roots = []
    steps = 1440
    previous_lam = 0.0
    previous_value = altitude_sine(previous_lam)
    for index in range(1, steps + 1):
        current_lam = 2.0 * pi * index / steps
        current_value = altitude_sine(current_lam)
        if previous_value == 0.0 or previous_value * current_value < 0.0:
            low, high = previous_lam, current_lam
            low_value = previous_value
            for _ in range(60):
                middle = (low + high) / 2.0
                middle_value = altitude_sine(middle)
                if low_value * middle_value <= 0.0:
                    high = middle
                else:
                    low, low_value = middle, middle_value
            root = (low + high) / 2.0

            # Determine whether this horizon crossing is rising by checking
            # the altitude change for a small forward sidereal-time advance.
            def altitude_at(theta_value):
                x = cos(root)
                y = sin(root) * cos(eps)
                z = sin(root) * sin(eps)
                value = (
                    cos(phi) * cos(theta_value) * x
                    + cos(phi) * sin(theta_value) * y
                    + sin(phi) * z
                )
                return value

            if altitude_at(theta + 1e-6) > altitude_at(theta - 1e-6):
                roots.append(root)
        previous_lam, previous_value = current_lam, current_value

    assert len(roots) == 1
    expected = (roots[0] * 180.0 / pi) % 360.0
    actual = ascendant_from_local_sidereal_time(sidereal, latitude, obliquity)
    assert actual == pytest.approx(expected, abs=1e-7)


@pytest.mark.parametrize(
    "sidereal,latitude,obliquity",
    [(float("nan"), 26.45, 23.4), (0.0, 91.0, 23.4),
     (0.0, 90.0, 23.4), (0.0, -90.0, 23.4),
     (0.0, 26.45, -0.1), (True, 0.0, 23.4),
     (0.0, False, 23.4), (0.0, 0.0, float("inf"))],
)
def test_ascendant_spherical_transform_rejects_invalid_inputs(
    sidereal, latitude, obliquity
):
    from precision_ephemeris import ascendant_from_local_sidereal_time
    with pytest.raises(ValueError):
        ascendant_from_local_sidereal_time(sidereal, latitude, obliquity)



def test_free_mode_ascendant_uses_rising_horizon_intersection(monkeypatch):
    import vedic_calc

    moment = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)
    latitude, longitude = 26.45, 80.33
    monkeypatch.setattr(
        vedic_calc, "tropical_longitudes",
        lambda _moment: {"Sun": 280.0, "Moon": 15.0},
    )
    chart = calculate_kundli(moment, latitude, longitude)
    centuries = (jd(moment) - 2451545.0) / 36525.0
    gmst = (280.46061837 + 360.98564736629 * (jd(moment) - 2451545.0)
            + 0.000387933 * centuries**2 - centuries**3 / 38710000) % 360.0
    lst = (gmst + longitude) % 360.0
    obliquity = 23.439291 - 0.0130042 * centuries
    expected_tropical = ascendant_from_local_sidereal_time(
        lst, latitude, obliquity
    )
    expected_sidereal = (expected_tropical - ayanamsa_lahiri_approx(moment)) % 360.0

    assert chart["lagna"]["longitude_degrees"] == pytest.approx(
        round(expected_sidereal, 4), abs=0.0001
    )
    assert chart["ascendant_calculation"] == (
        "approximate_GMST_and_obliquity_eastern_horizon_rising_intersection"
    )


def test_kundli_sidereal_planets_and_lagna_share_one_ayanamsa_transform():
    moment = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)
    tropical = {"Sun": 280.0, "Moon": 15.0, "Mars": 210.0}
    expected = to_sidereal_longitudes(tropical, moment)
    chart = calculate_kundli(
        moment, 26.45, 80.33,
        tropical_override=tropical,
        ascendant_tropical_override=100.0,
    )

    # All D1 planetary longitudes, including the mean nodes, must use the
    # same Lahiri offset as the shared astronomy adapter.
    for body, longitude in expected.items():
        assert chart["planets"][body]["longitude_degrees"] == pytest.approx(
            longitude, abs=0.000051
        )

    expected_lagna = (100.0 - ayanamsa_lahiri_approx(moment)) % 360.0
    assert chart["lagna"]["longitude_degrees"] == pytest.approx(
        expected_lagna, abs=0.000051
    )

    # Every planet must appear in exactly the whole-sign house implied by
    # its sidereal sign relative to the sidereal lagna sign.
    lagna_sign = int(expected_lagna // 30)
    for body, longitude in expected.items():
        expected_house = ((int(longitude // 30) - lagna_sign) % 12) + 1
        assert chart["planets"][body]["house"] == expected_house
        assert body in chart["houses"][expected_house - 1]["planets"]


@pytest.mark.parametrize("pada_index", range(108))
def test_nakshatra_pada_exact_boundary_enters_next_quarter(pada_index):
    from math import nextafter, inf

    boundary = pada_index * (360.0 / 108.0)
    if pada_index == 0:
        assert nakshatra_pada(0.0) == 1
        return
    assert nakshatra_pada(nextafter(boundary, -inf)) == ((pada_index - 1) % 4) + 1
    assert nakshatra_pada(boundary) == (pada_index % 4) + 1


@pytest.mark.parametrize("bad_longitude", [float("nan"), float("inf"), True, "12", None])
def test_nakshatra_pada_rejects_invalid_longitude(bad_longitude):
    with pytest.raises(ValueError, match="finite number"):
        nakshatra_pada(bad_longitude)


def test_kundli_and_panchang_include_nakshatra_pada():
    moment = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)
    chart = calculate_kundli(
        moment, 26.45, 80.33,
        tropical_override={"Sun": 280.0, "Moon": 15.0},
        ascendant_tropical_override=100.0,
    )
    assert 1 <= chart["planets"]["Moon"]["nakshatra_pada"] <= 4
    from vedic_calc import calculate_panchang
    panchang = calculate_panchang(moment, 26.45, 80.33,
                                  tropical_override={"Sun": 280.0, "Moon": 15.0})
    assert 1 <= panchang["nakshatra_pada"] <= 4


@pytest.mark.parametrize("boundary_index", range(1, 27))
def test_nakshatra_transition_immediately_before_and_at_boundary(boundary_index):
    from math import nextafter, inf

    boundary = boundary_index * 40.0 / 3.0
    assert nakshatra_index(nextafter(boundary, -inf)) == boundary_index - 1
    assert nakshatra_index(boundary) == boundary_index
    assert nakshatra_name(boundary) == NAKSHATRAS[boundary_index]


@pytest.mark.parametrize("bad_longitude", [float("nan"), float("inf"), True, "12", None])
def test_nakshatra_name_rejects_invalid_longitude(bad_longitude):
    with pytest.raises(ValueError, match="finite number"):
        nakshatra_name(bad_longitude)


@pytest.mark.parametrize("sidereal_angle,expected", [
    (0.0, 90.0), (90.0, 180.0), (180.0, 270.0), (270.0, 0.0),
])
def test_ascendant_spherical_transform_zero_obliquity_reference(sidereal_angle, expected):
    # With zero obliquity the rising intersection reduces exactly to LST + 90 degrees,
    # independent of latitude. This is a mathematical invariant, not an
    # ephemeris-based real-sky accuracy claim.
    for latitude in (-66.0, -23.5, 0.0, 26.45, 66.0):
        assert ascendant_from_local_sidereal_time(
            sidereal_angle, latitude, 0.0
        ) == pytest.approx(expected)


def test_ascendant_transform_is_invariant_under_full_sidereal_turn():
    base = ascendant_from_local_sidereal_time(123.456, 26.45, 23.4)
    shifted = ascendant_from_local_sidereal_time(483.456, 26.45, 23.4)
    assert shifted == pytest.approx(base, abs=1e-10)


@pytest.mark.parametrize("latitude", [-90.0, 90.0])
def test_ascendant_transform_rejects_geographic_poles(latitude):
    with pytest.raises(ValueError, match="geographic pole"):
        ascendant_from_local_sidereal_time(120.0, latitude, 23.4)


@pytest.mark.parametrize("boundary_index", range(1, 27))
def test_panchang_nakshatra_and_yoga_use_shared_exact_boundaries(boundary_index, monkeypatch):
    import vedic_calc
    from vedic_calc import _panchang_indices
    monkeypatch.setattr(vedic_calc, "ayanamsa_lahiri_approx", lambda _moment: 0.0)
    boundary = boundary_index * 40.0 / 3.0
    before = __import__("math").nextafter(boundary, float("-inf"))
    after = __import__("math").nextafter(boundary, float("inf"))
    moment = datetime(2026, 12, 8, tzinfo=timezone.utc)
    before_positions = {"Sun": 0.0, "Moon": before}
    after_positions = {"Sun": 0.0, "Moon": after}
    assert _panchang_indices(moment, before_positions)["nakshatra"] == boundary_index - 1
    assert _panchang_indices(moment, after_positions)["nakshatra"] == boundary_index
    assert _panchang_indices(moment, before_positions)["yoga"] == boundary_index - 1
    assert _panchang_indices(moment, after_positions)["yoga"] == boundary_index
    from vedic_calc import calculate_panchang, YOGAS
    before_panchang = calculate_panchang(moment, 26.45, 80.33, before_positions)
    after_panchang = calculate_panchang(moment, 26.45, 80.33, after_positions)
    assert before_panchang["nakshatra"] != after_panchang["nakshatra"]
    assert before_panchang["yoga"] == YOGAS[boundary_index - 1]
    assert after_panchang["yoga"] == YOGAS[boundary_index]


@pytest.mark.parametrize(
    "segment_count,limb,boundaries",
    [(30, "tithi", range(1, 30)), (60, "karana", range(1, 60))],
)
def test_panchang_tithi_and_karana_use_exact_half_open_boundaries(
    segment_count, limb, boundaries, monkeypatch
):
    import math
    import vedic_calc
    from vedic_calc import _angular_segment_index, _panchang_indices, calculate_panchang

    monkeypatch.setattr(vedic_calc, "ayanamsa_lahiri_approx", lambda _moment: 0.0)
    moment = datetime(2026, 12, 8, tzinfo=timezone.utc)
    for boundary_index in boundaries:
        boundary = boundary_index * (360.0 / segment_count)
        before = math.nextafter(boundary, float("-inf"))
        after = math.nextafter(boundary, float("inf"))
        assert _angular_segment_index(before, segment_count) == boundary_index - 1
        assert _angular_segment_index(boundary, segment_count) == boundary_index
        assert _angular_segment_index(after, segment_count) == boundary_index
        before_positions = {"Sun": 0.0, "Moon": before}
        exact_positions = {"Sun": 0.0, "Moon": boundary}
        after_positions = {"Sun": 0.0, "Moon": after}
        assert _panchang_indices(moment, before_positions)[limb] == boundary_index - 1
        assert _panchang_indices(moment, exact_positions)[limb] == boundary_index
        assert _panchang_indices(moment, after_positions)[limb] == boundary_index
        before_result = calculate_panchang(moment, 26.45, 80.33, before_positions)
        exact_result = calculate_panchang(moment, 26.45, 80.33, exact_positions)
        after_result = calculate_panchang(moment, 26.45, 80.33, after_positions)
        if limb == "tithi":
            assert before_result["tithi_number"] == boundary_index
            assert exact_result["tithi_number"] == boundary_index + 1
            assert after_result["tithi_number"] == boundary_index + 1
        else:
            assert before_result["karana"] != exact_result["karana"]
            assert exact_result["karana"] == after_result["karana"]



@pytest.mark.parametrize(
    "planet,lagna,expected_house",
    [
        (0.0, 0.0, 1),
        (29.999999, 0.0, 1),
        (30.0, 0.0, 2),
        (359.999999, 0.0, 12),
        (0.0, 330.0, 2),
        (329.999999, 330.0, 12),
        (330.0, 330.0, 1),
        (15.0, 45.0, 12),
        (45.0, 15.0, 2),
        (180.0, 0.0, 7),
        (0.0, 180.0, 7),
    ],
)
def test_whole_sign_house_assignment_respects_sign_boundaries_and_wrap(
    planet, lagna, expected_house
):
    from vedic_calc import whole_sign_house_number

    assert whole_sign_house_number(planet, lagna) == expected_house


@pytest.mark.parametrize(
    "planet,lagna",
    [
        (float("nan"), 0.0),
        (0.0, float("inf")),
        (True, 0.0),
        (0.0, False),
        ("30", 0.0),
    ],
)
def test_whole_sign_house_assignment_rejects_invalid_longitudes(planet, lagna):
    from vedic_calc import whole_sign_house_number

    with pytest.raises(ValueError):
        whole_sign_house_number(planet, lagna)



@pytest.mark.parametrize("lst,expected", [
    (0.0, 0.0), (90.0, 90.0), (180.0, 180.0), (270.0, 270.0),
    (360.0, 0.0), (-90.0, 270.0),
])
def test_midheaven_zero_obliquity_tracks_local_sidereal_angle(lst, expected):
    assert midheaven_from_local_sidereal_time(lst, 0.0) == pytest.approx(expected)


def test_midheaven_is_normalized_and_changes_with_obliquity():
    value = midheaven_from_local_sidereal_time(45.0, 23.4)
    assert 0.0 <= value < 360.0
    assert value != pytest.approx(45.0)


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), True, "20", None])
def test_midheaven_rejects_invalid_sidereal_angle(bad):
    with pytest.raises(ValueError, match="finite number"):
        midheaven_from_local_sidereal_time(bad, 23.4)


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), True, "23", None])
def test_midheaven_rejects_invalid_obliquity(bad):
    with pytest.raises(ValueError, match="finite number"):
        midheaven_from_local_sidereal_time(45.0, bad)
