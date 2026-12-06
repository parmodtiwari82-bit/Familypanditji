"""Boundary and rule tests for the supported Parashari divisional sign mappings."""
import pytest

from advanced_jyotish import divisional_sign, navamsa_sign


# Sign names follow Aries=0 through Pisces=11 in the engine.
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]


@pytest.mark.parametrize("longitude,expected", [
    (0.0, "Aries"), (3.333333333333333, "Aries"),
    (3.333333333333334, "Taurus"), (30.0, "Taurus"),
    (30.0 + 3.333333333333334, "Capricorn"),
    (359.999999, "Pisces"),
])
def test_navamsa_sign_segment_boundaries(longitude, expected):
    assert navamsa_sign(longitude) == expected


@pytest.mark.parametrize("sign_index,expected_first,expected_second", [
    (0, "Leo", "Cancer"),   # Aries: odd sign
    (1, "Cancer", "Leo"),   # Taurus: even sign
    (2, "Leo", "Cancer"),
    (11, "Cancer", "Leo"),
])
def test_hora_uses_odd_even_sign_rule(sign_index, expected_first, expected_second):
    start = sign_index * 30.0
    assert divisional_sign(start + 1e-8, 2, "hora") == expected_first
    assert divisional_sign(start + 15.0, 2, "hora") == expected_second


@pytest.mark.parametrize("method,division,sign_index,expected", [
    ("drekkana", 3, 0, ["Aries", "Leo", "Sagittarius"]),
    ("drekkana", 3, 1, ["Taurus", "Virgo", "Capricorn"]),
    ("saptamsa", 7, 0, ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra"]),
    ("saptamsa", 7, 1, ["Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces", "Aries", "Taurus"]),
    ("dashamsa", 10, 0, ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn"]),
    ("dashamsa", 10, 1, ["Capricorn", "Aquarius", "Pisces", "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra"]),
    ("dwadasamsa", 12, 0, SIGNS),
    ("dwadasamsa", 12, 1, SIGNS[1:] + SIGNS[:1]),
])
def test_varga_sign_sequence_by_segment(method, division, sign_index, expected):
    start = sign_index * 30.0
    segment_width = 30.0 / division
    actual = [
        divisional_sign(start + (part + 0.5) * segment_width, division, method)
        for part in range(division)
    ]
    assert actual == expected


@pytest.mark.parametrize("method,division", [
    ("drekkana", 3), ("saptamsa", 7), ("dashamsa", 10), ("dwadasamsa", 12)
])
def test_varga_exact_segment_boundary_enters_next_part(method, division):
    boundary = 30.0 / division
    before = divisional_sign(boundary - 1e-8, division, method)
    at = divisional_sign(boundary, division, method)
    assert before != at


@pytest.mark.parametrize("longitude", [float("nan"), float("inf"), True, "10", None])
def test_navamsa_rejects_invalid_longitude(longitude):
    with pytest.raises(ValueError, match="finite number"):
        navamsa_sign(longitude)
