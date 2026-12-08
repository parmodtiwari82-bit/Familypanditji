"""Input-contract tests for divisional chart source positions."""
import pytest

from advanced_jyotish import calculate_divisional_charts, divisional_sign


def test_divisional_charts_reject_empty_or_non_mapping_source():
    with pytest.raises(ValueError, match="non-empty mapping"):
        calculate_divisional_charts({})
    with pytest.raises(ValueError, match="non-empty mapping"):
        calculate_divisional_charts(None)


@pytest.mark.parametrize("body", ["", "   ", None, 7])
def test_divisional_charts_reject_invalid_body_names(body):
    with pytest.raises(ValueError, match="body names"):
        calculate_divisional_charts({body: 120.0})


@pytest.mark.parametrize("longitude", [float("nan"), float("inf"), float("-inf"), True, "120.0", None])
def test_divisional_charts_reject_invalid_source_longitudes(longitude):
    with pytest.raises(ValueError, match="finite number"):
        calculate_divisional_charts({"Moon": longitude})


def test_divisional_charts_preserve_valid_source_body_set():
    result = calculate_divisional_charts({"Sun": 0.0, "Moon": 359.9999})
    assert set(result) == {"d1_rashi", "d2_hora", "d3_drekkana", "d4_chaturthamsa", "d7_saptamsa", "d9_navamsa", "d10_dashamsa", "d12_dwadasamsa", "d16_shodashamsa", "d20_vimshamsa", "d24_chaturvimshamsa", "d27_bhamsa", "d30_trimsamsa", "d40_khavedamsa", "d45_akshavedamsa", "d60_shashtiamsa"}
    assert all(set(chart) == {"Sun", "Moon"} for chart in result.values())


@pytest.mark.parametrize(
    ("longitude", "division", "method", "expected"),
    [
        (0.0, 16, "shodashamsa", "मेष"),
        (30.0, 16, "shodashamsa", "सिंह"),
        (60.0, 16, "shodashamsa", "धनु"),
        (0.0, 20, "vimshamsa", "मेष"),
        (30.0, 20, "vimshamsa", "धनु"),
        (60.0, 20, "vimshamsa", "सिंह"),
        (0.0, 24, "chaturvimshamsa", "सिंह"),
        (30.0, 24, "chaturvimshamsa", "कर्क"),
        (0.0, 27, "bhamsa", "मेष"),
        (30.0, 27, "bhamsa", "कर्क"),
        (60.0, 27, "bhamsa", "तुला"),
        (0.0, 30, "trimsamsa", "मेष"),
        (5.0, 30, "trimsamsa", "कुम्भ"),
        (30.0, 30, "trimsamsa", "वृषभ"),
        (0.0, 60, "shashtiamsa", "मेष"),
        (30.0, 60, "shashtiamsa", "तुला"),
    ],
)
def test_additional_varga_start_signs_and_trimsamsa_boundaries(
    longitude, division, method, expected
):
    assert divisional_sign(longitude, division, method) == expected


def test_divisional_sign_rejects_divisions_above_supported_limit():
    with pytest.raises(ValueError, match="between 1 and 60"):
        divisional_sign(10.0, 61, "shashtiamsa")


@pytest.mark.parametrize(
    ("longitude", "expected"),
    [
        (5.0, "कुम्भ"), (10.0, "धनु"), (18.0, "मिथुन"), (25.0, "तुला"),
        (35.0, "कन्या"), (42.0, "मीन"), (50.0, "मकर"), (55.0, "वृश्चिक"),
    ],
)
def test_trimsamsa_uses_next_lord_at_each_unequal_segment_boundary(longitude, expected):
    assert divisional_sign(longitude, 30, "trimsamsa") == expected


def test_shashtiamsa_maps_all_sixty_parts_in_all_twelve_signs():
    from vedic_calc import SIGNS

    # Exhaustively verify all 720 sign/part combinations using the
    # Parashari odd/even starting signs: Aries for odd, Libra for even.
    for natal_sign in range(12):
        first_sign = 0 if natal_sign % 2 == 0 else 6
        for part in range(60):
            longitude = natal_sign * 30.0 + part * 0.5
            expected = SIGNS[(first_sign + part) % 12]
            assert divisional_sign(longitude, 60, "shashtiamsa") == expected
