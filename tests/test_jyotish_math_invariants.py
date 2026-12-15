"""Mathematical invariants for classical Jyotish derivations.

These tests verify internal formula consistency only; they do not certify
ephemeris accuracy, ayanamsa choice, regional conventions, or predictions.
"""
import pytest

from advanced_jyotish import navamsa_sign, divisional_sign


def test_navamsa_starts_and_pada_boundaries():
    assert navamsa_sign(0.0) == "मेष"
    assert navamsa_sign(30.0 / 9.0 - 1e-7) == "मेष"
    assert navamsa_sign(30.0 / 9.0) == "वृषभ"
    assert navamsa_sign(2 * 30.0 / 9.0) == "मिथुन"


def test_navamsa_classical_starting_signs_for_fixed_dual_and_movable_rashis():
    assert navamsa_sign(30.0) == "मकर"   # Taurus: ninth sign
    assert navamsa_sign(60.0) == "तुला"   # Gemini: fifth sign
    assert navamsa_sign(90.0) == "कर्क"   # Cancer: same sign


def test_hora_alternates_leo_and_cancer_by_sign_parity():
    assert divisional_sign(0.0, 2, "hora") == "सिंह"
    assert divisional_sign(15.0, 2, "hora") == "कर्क"
    assert divisional_sign(30.0, 2, "hora") == "कर्क"
    assert divisional_sign(45.0, 2, "hora") == "सिंह"


def test_drekkana_uses_same_fifth_and_ninth_signs():
    assert divisional_sign(0.0, 3, "drekkana") == "मेष"
    assert divisional_sign(10.0, 3, "drekkana") == "सिंह"
    assert divisional_sign(20.0, 3, "drekkana") == "धनु"


def test_saptamsa_and_dashamsa_even_sign_offsets():
    assert divisional_sign(30.0, 7, "saptamsa") == "वृश्चिक"
    assert divisional_sign(30.0, 10, "dashamsa") == "मकर"


def test_dwadasamsa_advances_one_sign_per_part():
    assert divisional_sign(30.0, 12, "dwadasamsa") == "वृषभ"
    assert divisional_sign(32.5, 12, "dwadasamsa") == "मिथुन"


@pytest.mark.parametrize("division", [0, 31, 1.5, "9", True])
def test_divisional_chart_rejects_invalid_division(division):
    with pytest.raises(ValueError, match="division must be an integer"):
        divisional_sign(12.0, division, "dwadasamsa")


@pytest.mark.parametrize("longitude", [float("nan"), float("inf"), float("-inf"), "12", True, None])
def test_divisional_chart_rejects_non_finite_or_non_numeric_longitude(longitude):
    with pytest.raises(ValueError, match="longitude must be a finite number"):
        divisional_sign(longitude, 9, "dwadasamsa")


@pytest.mark.parametrize("longitude", [float("nan"), float("inf"), float("-inf"), "12", True, None])
def test_navamsa_rejects_non_finite_or_non_numeric_longitude(longitude):
    with pytest.raises(ValueError, match="longitude must be a finite number"):
        navamsa_sign(longitude)


def test_divisional_chart_rejects_unknown_method():
    with pytest.raises(ValueError, match="unsupported varga method"):
        divisional_sign(12.0, 9, "unknown")


def test_longitude_normalization_accepts_valid_negative_and_wrapped_values():
    assert navamsa_sign(-360.0) == navamsa_sign(0.0)
    assert divisional_sign(720.0, 9, "dwadasamsa") == divisional_sign(0.0, 9, "dwadasamsa")


def test_jpl_mode_kundli_and_advanced_charts_include_mean_rahu_ketu():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from vedic_calc import calculate_kundli
    from advanced_jyotish import calculate_advanced_jyotish

    birth = datetime(1982, 1, 1, 0, 30, tzinfo=ZoneInfo("Asia/Kolkata"))
    tropical = {
        "Sun": 280.0, "Moon": 100.0, "Mercury": 275.0,
        "Venus": 300.0, "Mars": 210.0, "Jupiter": 190.0, "Saturn": 200.0,
    }

    chart = calculate_kundli(birth, 26.4499, 80.3319, tropical_override=tropical)
    assert {"Rahu", "Ketu"} <= set(chart["planets"])
    assert abs(
        (chart["planets"]["Ketu"]["longitude_degrees"]
         - chart["planets"]["Rahu"]["longitude_degrees"]) % 360 - 180
    ) < 0.001

    advanced = calculate_advanced_jyotish(
        birth, 26.4499, 80.3319, tropical_override=tropical,
        ascendant_sidereal_override=45.0,
    )
    assert {"Rahu", "Ketu", "Lagna"} <= set(advanced["navamsa_d9"])
    assert {"Rahu", "Ketu", "Lagna"} <= set(advanced["divisional_charts"]["d10_dashamsa"])
    assert advanced["navamsa_d9"]["Lagna"]["rashi"] == navamsa_sign(45.0)
    assert advanced["lagna_sidereal_longitude_degrees"] == 45.0



@pytest.mark.parametrize("longitude", [float("nan"), float("inf"), float("-inf"), "12", True, None])
def test_vimshottari_rejects_invalid_moon_longitude(longitude):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from advanced_jyotish import calculate_vimshottari

    birth = datetime(1982, 1, 1, 0, 30, tzinfo=ZoneInfo("Asia/Kolkata"))
    with pytest.raises(ValueError, match="longitude must be a finite number"):
        calculate_vimshottari(birth, longitude)


def test_vimshottari_rejects_naive_birth_datetime():
    from datetime import datetime
    from advanced_jyotish import calculate_vimshottari

    with pytest.raises(ValueError, match="timezone-aware datetime"):
        calculate_vimshottari(datetime(1982, 1, 1, 0, 30), 100.0)


def test_vimshottari_accepts_wrapped_finite_moon_longitude():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from advanced_jyotish import calculate_vimshottari

    birth = datetime(1982, 1, 1, 0, 30, tzinfo=ZoneInfo("Asia/Kolkata"))
    normalized = calculate_vimshottari(birth, 100.0)
    wrapped = calculate_vimshottari(birth, 460.0)
    assert normalized["birth_nakshatra"] == wrapped["birth_nakshatra"]
    assert normalized["birth_period"] == wrapped["birth_period"]


@pytest.mark.parametrize("latitude,longitude", [
    (float("nan"), 80.0), (float("inf"), 80.0), (91.0, 80.0),
    (26.0, float("nan")), (26.0, float("-inf")), (26.0, 181.0),
    (True, 80.0), (26.0, False),
])
def test_kundli_rejects_invalid_coordinates(latitude, longitude):
    from datetime import datetime, timezone
    from vedic_calc import calculate_kundli

    with pytest.raises(ValueError):
        calculate_kundli(datetime(2000, 1, 1, tzinfo=timezone.utc), latitude, longitude)


def test_kundli_rejects_naive_datetime_and_invalid_astronomy_overrides():
    from datetime import datetime, timezone
    from vedic_calc import calculate_kundli

    with pytest.raises(ValueError, match="timezone-aware datetime"):
        calculate_kundli(datetime(2000, 1, 1), 0.0, 0.0)
    birth = datetime(2000, 1, 1, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="Sun and Moon"):
        calculate_kundli(birth, 0.0, 0.0, tropical_override={"Sun": 1.0})
    with pytest.raises(ValueError, match="Moon longitude must be a finite number"):
        calculate_kundli(birth, 0.0, 0.0, tropical_override={"Sun": 1.0, "Moon": float("nan")})
    with pytest.raises(ValueError, match="Moon longitude must be in \[0, 360\)"):
        calculate_kundli(birth, 0.0, 0.0, tropical_override={"Sun": 1.0, "Moon": 360.0})


def test_kundli_rejects_non_finite_ascendant_override():
    from datetime import datetime, timezone
    from vedic_calc import calculate_kundli

    with pytest.raises(ValueError, match="ascendant_tropical_override must be a finite number"):
        calculate_kundli(datetime(2000, 1, 1, tzinfo=timezone.utc), 0.0, 0.0, ascendant_tropical_override=float("nan"))


def test_panchang_rejects_invalid_coordinates_even_with_external_positions():
    from datetime import datetime, timezone
    from vedic_calc import calculate_panchang

    with pytest.raises(ValueError, match="latitude must be between"):
        calculate_panchang(datetime(2000, 1, 1, tzinfo=timezone.utc), 90.1, 0.0, tropical_override={"Sun": 10.0, "Moon": 20.0})



def test_advanced_jyotish_rejects_invalid_coordinates_and_ascendant_override():
    from datetime import datetime, timezone
    from advanced_jyotish import calculate_advanced_jyotish

    birth = datetime(2000, 1, 1, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="longitude must be between"):
        calculate_advanced_jyotish(birth, 0.0, 181.0)
    with pytest.raises(ValueError, match="timezone-aware datetime"):
        calculate_advanced_jyotish(datetime(2000, 1, 1), 0.0, 0.0)
    with pytest.raises(ValueError, match="ascendant_sidereal_override"):
        calculate_advanced_jyotish(birth, 0.0, 0.0, ascendant_sidereal_override=float("nan"))
    with pytest.raises(ValueError, match="ascendant_sidereal_override"):
        calculate_advanced_jyotish(birth, 0.0, 0.0, ascendant_sidereal_override=360.0)


def test_low_precision_sun_vector_uses_geocentric_schlyter_convention():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from vedic_calc import tropical_longitudes

    zone = ZoneInfo("Asia/Kolkata")
    jan_1982 = tropical_longitudes(datetime(1982, 1, 1, 0, 30, tzinfo=zone))
    dec_1990 = tropical_longitudes(datetime(1990, 12, 10, 0, 40, tzinfo=zone))

    # The Schlyter Earth-elements tuple is the geocentric Sun vector.
    # These broad seasonal ranges catch the previous 180-degree sign inversion.
    assert 270.0 < jan_1982["Sun"] < 290.0
    assert 250.0 < dec_1990["Sun"] < 270.0
    assert 0.0 <= jan_1982["Mercury"] < 360.0
    assert 0.0 <= dec_1990["Venus"] < 360.0


def test_approximate_chart_nodes_use_the_shared_j2000_mean_node_epoch():
    from datetime import datetime, timezone
    from vedic_calc import mean_node_longitudes, tropical_longitudes

    for moment in (
        datetime(2000, 1, 1, 12, 0, tzinfo=timezone.utc),
        datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc),
        datetime(1990, 12, 10, 0, 40, tzinfo=timezone.utc),
        datetime(2026, 12, 12, 12, 0, tzinfo=timezone.utc),
    ):
        expected_rahu, expected_ketu = mean_node_longitudes(moment)
        actual = tropical_longitudes(moment)
        assert abs((actual["Rahu"] - expected_rahu + 180.0) % 360.0 - 180.0) < 1e-10
        assert abs((actual["Ketu"] - expected_ketu + 180.0) % 360.0 - 180.0) < 1e-10

    rahu_at_j2000, ketu_at_j2000 = mean_node_longitudes(
        datetime(2000, 1, 1, 12, 0, tzinfo=timezone.utc)
    )
    assert abs(rahu_at_j2000 - 125.04452) < 1e-9
    assert abs((ketu_at_j2000 - rahu_at_j2000) % 360.0 - 180.0) < 1e-9
