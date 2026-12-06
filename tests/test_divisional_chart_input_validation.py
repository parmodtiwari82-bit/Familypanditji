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
    assert set(result) == {"d2_hora", "d3_drekkana", "d4_chaturthamsa", "d7_saptamsa", "d9_navamsa", "d10_dashamsa", "d12_dwadasamsa", "d16_shodashamsa", "d20_vimshamsa", "d24_chaturvimshamsa", "d27_bhamsa", "d30_trimsamsa", "d60_shashtiamsa"}
    assert all(set(chart) == {"Sun", "Moon"} for chart in result.values())


@pytest.mark.parametrize(
    ("longitude", "division", "method", "expected"),
    [
        (0.0, 16, "shodashamsa", "Aries"),
        (30.0, 16, "shodashamsa", "Leo"),
        (60.0, 16, "shodashamsa", "Sagittarius"),
        (0.0, 20, "vimshamsa", "Aries"),
        (30.0, 20, "vimshamsa", "Sagittarius"),
        (60.0, 20, "vimshamsa", "Leo"),
        (0.0, 24, "chaturvimshamsa", "Leo"),
        (30.0, 24, "chaturvimshamsa", "Cancer"),
        (0.0, 27, "bhamsa", "Aries"),
        (30.0, 27, "bhamsa", "Cancer"),
        (60.0, 27, "bhamsa", "Libra"),
        (0.0, 30, "trimsamsa", "Aries"),
        (5.0, 30, "trimsamsa", "Aquarius"),
        (30.0, 30, "trimsamsa", "Taurus"),
        (0.0, 60, "shashtiamsa", "Aries"),
        (30.0, 60, "shashtiamsa", "Libra"),
    ],
)
def test_additional_varga_start_signs_and_trimsamsa_boundaries(
    longitude, division, method, expected
):
    assert divisional_sign(longitude, division, method) == expected


def test_divisional_sign_rejects_divisions_above_supported_limit():
    with pytest.raises(ValueError, match="between 1 and 60"):
        divisional_sign(10.0, 61, "shashtiamsa")
