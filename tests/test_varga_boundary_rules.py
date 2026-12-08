"""Boundary and rule tests for the supported Parashari divisional sign mappings."""
import pytest

from advanced_jyotish import divisional_sign, navamsa_sign
from vedic_calc import SIGNS


@pytest.mark.parametrize("longitude,expected", [
    (0.0, "मेष"), (3.333333333333333, "मेष"),
    (3.333333333333334, "वृषभ"), (30.0, "मकर"),
    (30.0 + 3.333333333333334, "कुम्भ"),
    (359.999999, "मीन"),
])
def test_navamsa_sign_segment_boundaries(longitude, expected):
    assert navamsa_sign(longitude) == expected


@pytest.mark.parametrize("sign_index,expected_first,expected_second", [
    (0, "सिंह", "कर्क"),   # Aries: odd sign
    (1, "कर्क", "सिंह"),   # Taurus: even sign
    (2, "सिंह", "कर्क"),
    (11, "कर्क", "सिंह"),
])
def test_hora_uses_odd_even_sign_rule(sign_index, expected_first, expected_second):
    start = sign_index * 30.0
    assert divisional_sign(start + 1e-8, 2, "hora") == expected_first
    assert divisional_sign(start + 15.0, 2, "hora") == expected_second


@pytest.mark.parametrize("method,division,sign_index,expected", [
    ("drekkana", 3, 0, ["मेष", "सिंह", "धनु"]),
    ("drekkana", 3, 1, ["वृषभ", "कन्या", "मकर"]),
    ("saptamsa", 7, 0, ["मेष", "वृषभ", "मिथुन", "कर्क", "सिंह", "कन्या", "तुला"]),
    ("saptamsa", 7, 1, ["वृश्चिक", "धनु", "मकर", "कुम्भ", "मीन", "मेष", "वृषभ"]),
    ("dashamsa", 10, 0, ["मेष", "वृषभ", "मिथुन", "कर्क", "सिंह", "कन्या", "तुला", "वृश्चिक", "धनु", "मकर"]),
    ("dashamsa", 10, 1, ["मकर", "कुम्भ", "मीन", "मेष", "वृषभ", "मिथुन", "कर्क", "सिंह", "कन्या", "तुला"]),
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

@pytest.mark.parametrize("sign_index,expected_start", [
    (0, 0), (1, 9), (2, 6), (3, 3), (4, 0), (5, 9),
    (6, 6), (7, 3), (8, 0), (9, 9), (10, 6), (11, 3),
])
def test_navamsa_first_segment_uses_movable_fixed_dual_start_rule(sign_index, expected_start):
    longitude = sign_index * 30.0 + 1e-6
    assert navamsa_sign(longitude) == SIGNS[expected_start]

@pytest.mark.parametrize("sign_index,expected", [
    (0, ["मेष", "कर्क", "तुला", "मकर"]),
    (1, ["सिंह", "वृश्चिक", "कुम्भ", "वृषभ"]),
    (2, ["धनु", "मीन", "मिथुन", "कन्या"]),
    (3, ["कर्क", "तुला", "मकर", "मेष"]),
])
def test_chaturthamsa_uses_movable_fixed_dual_start_rule(sign_index, expected):
    start = sign_index * 30.0
    actual = [
        divisional_sign(start + (part + 0.5) * 7.5, 4, "chaturthamsa")
        for part in range(4)
    ]
    assert actual == expected


def test_chaturthamsa_exact_boundary_enters_next_quarter():
    boundary = 7.5
    assert divisional_sign(boundary - 1e-8, 4, "chaturthamsa") == "मेष"
    assert divisional_sign(boundary, 4, "chaturthamsa") == "कर्क"


def test_calculate_divisional_charts_includes_d4():
    from advanced_jyotish import calculate_divisional_charts

    charts = calculate_divisional_charts({"Sun": 1.0, "Moon": 121.0})
    assert "d4_chaturthamsa" in charts
    assert charts["d4_chaturthamsa"]["Sun"]["rashi"] == "मेष"
    assert charts["d4_chaturthamsa"]["Moon"]["rashi"] == "वृश्चिक"


@pytest.mark.parametrize(
    "sign_start,expected",
    [
        (0.0, ["मेष", "कुम्भ", "धनु", "मिथुन", "तुला"]),
        (30.0, ["वृषभ", "कन्या", "मीन", "मकर", "वृश्चिक"]),
    ],
)
def test_trimsamsa_all_five_unequal_segments_for_both_sign_parities(sign_start, expected):
    boundaries = (0.0, 5.0, 10.0, 18.0, 25.0)
    actual = [
        divisional_sign(sign_start + lower + (upper - lower) / 2, 30, "trimsamsa")
        for lower, upper in zip(boundaries, (5.0, 10.0, 18.0, 25.0, 30.0))
    ]
    assert actual == expected


@pytest.mark.parametrize(
    "sign_start,boundaries,expected_at_boundary",
    [
        (0.0, (5.0, 10.0, 18.0, 25.0), ["कुम्भ", "धनु", "मिथुन", "तुला"]),
        (30.0, (5.0, 12.0, 20.0, 25.0), ["कन्या", "मीन", "मकर", "वृश्चिक"]),
    ],
)
def test_trimsamsa_exact_boundaries_enter_the_next_unequal_segment(
    sign_start, boundaries, expected_at_boundary
):
    for degree, expected in zip(boundaries, expected_at_boundary):
        assert divisional_sign(sign_start + degree, 30, "trimsamsa") == expected


@pytest.mark.parametrize("sign_index", range(12))
def test_shashtiamsa_first_part_starts_from_parashari_odd_even_reference(sign_index):
    first_sign = 0 if sign_index % 2 == 0 else 6
    assert divisional_sign(sign_index * 30.0 + 1e-6, 60, "shashtiamsa") == SIGNS[first_sign]


@pytest.mark.parametrize("sign_index", range(12))
def test_shashtiamsa_maps_all_sixty_parts_from_parashari_odd_even_start(sign_index):
    start = sign_index * 30.0
    first_sign = 0 if sign_index % 2 == 0 else 6
    actual = [
        divisional_sign(start + (part + 0.5) * 0.5, 60, "shashtiamsa")
        for part in range(60)
    ]
    expected = [SIGNS[(first_sign + part) % 12] for part in range(60)]
    assert actual == expected


@pytest.mark.parametrize("sign_index", range(12))
def test_shashtiamsa_each_half_degree_boundary_enters_next_varga(sign_index):
    sign_start = sign_index * 30.0
    first_sign = 0 if sign_index % 2 == 0 else 6
    for part in range(1, 60):
        boundary = sign_start + part * 0.5
        previous_sign = SIGNS[(first_sign + part - 1) % 12]
        next_sign = SIGNS[(first_sign + part) % 12]
        assert divisional_sign(boundary - 1e-8, 60, "shashtiamsa") == previous_sign
        assert divisional_sign(boundary, 60, "shashtiamsa") == next_sign


@pytest.mark.parametrize("sign_index", range(12))
def test_navamsa_each_3_degree_20_minute_boundary_enters_next_part(sign_index):
    sign_start = sign_index * 30.0
    if sign_index % 3 == 0:
        start_sign = sign_index
    elif sign_index % 3 == 1:
        start_sign = (sign_index + 8) % 12
    else:
        start_sign = (sign_index + 4) % 12
    navamsa_span = 30.0 / 9.0
    for pada in range(1, 9):
        boundary = sign_start + pada * navamsa_span
        assert navamsa_sign(boundary - 1e-8) == SIGNS[(start_sign + pada - 1) % 12]
        assert navamsa_sign(boundary) == SIGNS[(start_sign + pada) % 12]


@pytest.mark.parametrize("sign_index", range(12))
def test_saptamsa_each_segment_boundary_enters_next_part(sign_index):
    sign_start = sign_index * 30.0
    for part in range(1, 7):
        boundary = sign_start + part * (30.0 / 7.0)
        offset = 0 if sign_index % 2 == 0 else 6
        before_expected = SIGNS[(sign_index + offset + part - 1) % 12]
        at_expected = SIGNS[(sign_index + offset + part) % 12]
        assert divisional_sign(boundary - 1e-8, 7, "saptamsa") == before_expected
        assert divisional_sign(boundary, 7, "saptamsa") == at_expected


@pytest.mark.parametrize("sign_index,expected", [
    (0, "मेष"), (1, "तुला"), (2, "मेष"), (3, "तुला"),
])
def test_khavedamsa_d40_odd_even_sign_starts(sign_index, expected):
    assert divisional_sign(sign_index * 30.0 + 1e-6, 40, "khavedamsa") == expected


@pytest.mark.parametrize("sign_index,expected", [
    (0, "मेष"), (1, "सिंह"), (2, "धनु"), (3, "मेष"),
    (4, "सिंह"), (5, "धनु"), (6, "मेष"), (7, "सिंह"),
    (8, "धनु"), (9, "मेष"), (10, "सिंह"), (11, "धनु"),
])
def test_akshavedamsa_d45_movable_fixed_dual_starts(sign_index, expected):
    assert divisional_sign(sign_index * 30.0 + 1e-6, 45, "akshavedamsa") == expected


def test_shodashavarga_catalog_contains_all_sixteen_classical_charts():
    from advanced_jyotish import calculate_divisional_charts

    charts = calculate_divisional_charts({"Sun": 1.0, "Moon": 121.0})
    expected = {
        "d1_rashi", "d2_hora", "d3_drekkana", "d4_chaturthamsa", "d7_saptamsa",
        "d9_navamsa", "d10_dashamsa", "d12_dwadasamsa", "d16_shodashamsa",
        "d20_vimshamsa", "d24_chaturvimshamsa", "d27_bhamsa",
        "d30_trimsamsa", "d40_khavedamsa", "d45_akshavedamsa",
        "d60_shashtiamsa",
    }
    assert expected <= set(charts)



@pytest.mark.parametrize("sign_index", range(12))
def test_khavedamsa_d40_all_part_boundaries_follow_odd_even_start(sign_index):
    sign_start = sign_index * 30.0
    first_sign = 0 if sign_index % 2 == 0 else 6
    for part in range(1, 40):
        boundary = sign_start + part * 0.75
        assert divisional_sign(boundary - 1e-8, 40, "khavedamsa") == SIGNS[(first_sign + part - 1) % 12]
        assert divisional_sign(boundary, 40, "khavedamsa") == SIGNS[(first_sign + part) % 12]


@pytest.mark.parametrize("sign_index", range(12))
def test_akshavedamsa_d45_all_part_boundaries_follow_movable_fixed_dual_start(sign_index):
    sign_start = sign_index * 30.0
    first_sign = (0, 4, 8)[sign_index % 3]
    width = 30.0 / 45.0
    for part in range(1, 45):
        boundary = sign_start + part * width
        assert divisional_sign(boundary - 1e-8, 45, "akshavedamsa") == SIGNS[(first_sign + part - 1) % 12]
        assert divisional_sign(boundary, 45, "akshavedamsa") == SIGNS[(first_sign + part) % 12]

@pytest.mark.parametrize("division,method", [
    (2, "hora"), (3, "drekkana"), (4, "chaturthamsa"),
    (7, "saptamsa"), (9, "navamsa"), (10, "dashamsa"),
    (12, "dwadasamsa"), (16, "shodashamsa"), (20, "vimshamsa"),
    (24, "chaturvimshamsa"), (27, "bhamsa"),
    (40, "khavedamsa"), (45, "akshavedamsa"), (60, "shashtiamsa"),
])
def test_varga_longitude_immediately_before_boundary_stays_in_previous_part(
    division, method
):
    from math import nextafter, inf

    # Pick the first boundary inside Aries. The immediately preceding
    # representable float must not be advanced by an arbitrary epsilon.
    boundary = 30.0 / division
    just_before = nextafter(boundary, -inf)
    assert divisional_sign(just_before, division, method) != divisional_sign(
        boundary, division, method
    )


def test_trimsamsa_longitude_immediately_before_five_degree_boundary_stays_previous():
    from math import nextafter, inf

    boundary = 5.0
    assert divisional_sign(nextafter(boundary, -inf), 30, "trimsamsa") == "मेष"
    assert divisional_sign(boundary, 30, "trimsamsa") == "कुम्भ"
