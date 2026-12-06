"""Input-contract tests for divisional chart source positions."""
import pytest

from advanced_jyotish import calculate_divisional_charts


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
    assert set(result) == {"d2_hora", "d3_drekkana", "d4_chaturthamsa", "d7_saptamsa", "d9_navamsa", "d10_dashamsa", "d12_dwadasamsa"}
    assert all(set(chart) == {"Sun", "Moon"} for chart in result.values())
