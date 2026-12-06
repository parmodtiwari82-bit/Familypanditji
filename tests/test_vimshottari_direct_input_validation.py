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


@pytest.mark.parametrize("longitude,expected", [
    (0.0, "मेष"),
    (30.0, "मकर"),
    (90.0, "कर्क"),
    (270.0, "मकर"),
])
def test_navamsa_sign_at_rashi_boundaries(longitude, expected):
    from advanced_jyotish import navamsa_sign
    assert navamsa_sign(longitude) == expected


def test_navamsa_sign_wraps_full_circle():
    from advanced_jyotish import navamsa_sign
    assert navamsa_sign(360.0) == navamsa_sign(0.0)
    assert navamsa_sign(720.0) == navamsa_sign(0.0)


@pytest.mark.parametrize("method,division,longitude,expected", [
    ("hora", 2, 0.0, "सिंह"),
    ("hora", 2, 15.0, "कर्क"),
    ("hora", 2, 30.0, "कर्क"),
    ("drekkana", 3, 0.0, "मेष"),
    ("drekkana", 3, 10.0, "सिंह"),
    ("drekkana", 3, 20.0, "धनु"),
    ("saptamsa", 7, 30.0, "वृश्चिक"),
    ("dashamsa", 10, 30.0, "मकर"),
    ("dwadasamsa", 12, 30.0, "वृषभ"),
])
def test_supported_varga_segment_rules(method, division, longitude, expected):
    from advanced_jyotish import divisional_sign
    assert divisional_sign(longitude, division, method) == expected


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -float("inf"), True, "12", None])
def test_varga_functions_reject_invalid_longitude(bad):
    from advanced_jyotish import divisional_sign, navamsa_sign
    with pytest.raises(ValueError, match="finite number"):
        navamsa_sign(bad)
    with pytest.raises(ValueError, match="finite number"):
        divisional_sign(bad, 3, "drekkana")


@pytest.mark.parametrize("method,wrong_division", [
    ("hora", 3),
    ("drekkana", 2),
    ("saptamsa", 10),
    ("dashamsa", 7),
    ("dwadasamsa", 11),
])
def test_varga_method_rejects_mismatched_division(method, wrong_division):
    from advanced_jyotish import divisional_sign

    with pytest.raises(ValueError, match="requires division"):
        divisional_sign(12.5, wrong_division, method)


@pytest.mark.parametrize("method,division", [
    ("hora", 2),
    ("drekkana", 3),
    ("saptamsa", 7),
    ("dashamsa", 10),
    ("dwadasamsa", 12),
])
def test_varga_method_accepts_its_canonical_division(method, division):
    from advanced_jyotish import divisional_sign

    assert divisional_sign(12.5, division, method)
