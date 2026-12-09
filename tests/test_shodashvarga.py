"""Boundary and output-contract tests for the complete Parashari Shodashvarga set."""
from advanced_jyotish import VARGA_METHODS, calculate_divisional_charts, divisional_position, divisional_sign


def test_all_sixteen_shodashvarga_outputs_are_present():
    positions = {
        "Sun": 10.0, "Moon": 220.0, "Mercury": 45.0, "Venus": 89.0,
        "Mars": 140.0, "Jupiter": 190.0, "Saturn": 270.0,
        "Rahu": 12.0, "Ketu": 192.0, "Lagna": 90.0,
    }
    charts = calculate_divisional_charts(positions)
    expected = {"d1_rashi"} | {f"d{n}_{name}" for n, name in VARGA_METHODS.items()}
    assert set(charts) == expected
    assert len(charts) == 16
    for chart in charts.values():
        assert set(chart) == set(positions)
        for placement in chart.values():
            assert placement["rashi"]
            assert 0 <= placement["degree_within_sign"] <= 30
            assert 0 <= placement["source_longitude_degrees"] < 360


def test_chaturthamsa_quarters_advance_by_three_signs():
    assert divisional_sign(0.0, 4, "chaturthamsa") == "मेष"
    assert divisional_sign(7.5, 4, "chaturthamsa") == "कर्क"
    assert divisional_sign(15.0, 4, "chaturthamsa") == "तुला"
    assert divisional_sign(22.5, 4, "chaturthamsa") == "मकर"


def test_shodashamsa_vimshamsa_and_siddhamsa_starting_signs():
    assert divisional_sign(0.0, 16, "shodashamsa") == "मेष"
    assert divisional_sign(30.0, 16, "shodashamsa") == "सिंह"
    assert divisional_sign(60.0, 16, "shodashamsa") == "धनु"
    assert divisional_sign(0.0, 20, "vimshamsa") == "मेष"
    assert divisional_sign(30.0, 20, "vimshamsa") == "धनु"
    assert divisional_sign(60.0, 20, "vimshamsa") == "सिंह"
    assert divisional_sign(0.0, 24, "siddhamsa") == "सिंह"
    assert divisional_sign(30.0, 24, "siddhamsa") == "कर्क"


def test_bhamsa_khavedamsa_akshavedamsa_and_shashtiamsa_starting_signs():
    assert divisional_sign(0.0, 27, "bhamsa") == "मेष"
    assert divisional_sign(30.0, 27, "bhamsa") == "कर्क"
    assert divisional_sign(60.0, 27, "bhamsa") == "तुला"
    assert divisional_sign(0.0, 40, "khavedamsa") == "मेष"
    assert divisional_sign(30.0, 40, "khavedamsa") == "तुला"
    assert divisional_sign(0.0, 45, "akshavedamsa") == "मेष"
    assert divisional_sign(30.0, 45, "akshavedamsa") == "सिंह"
    assert divisional_sign(60.0, 45, "akshavedamsa") == "धनु"
    assert divisional_sign(0.0, 60, "shashtiamsa") == "मेष"
    assert divisional_sign(30.0, 60, "shashtiamsa") == "तुला"


def test_parashari_trimsamsa_uses_unequal_segments_and_boundary_goes_forward():
    assert divisional_sign(0.0, 30, "trimsamsa") == "मेष"
    assert divisional_sign(5.0, 30, "trimsamsa") == "कुम्भ"
    assert divisional_sign(10.0, 30, "trimsamsa") == "धनु"
    assert divisional_sign(18.0, 30, "trimsamsa") == "मिथुन"
    assert divisional_sign(25.0, 30, "trimsamsa") == "तुला"
    assert divisional_sign(30.0, 30, "trimsamsa") == "वृषभ"
    assert divisional_sign(35.0, 30, "trimsamsa") == "कन्या"
    assert divisional_sign(42.0, 30, "trimsamsa") == "मीन"
    assert divisional_sign(50.0, 30, "trimsamsa") == "मकर"
    assert divisional_sign(55.0, 30, "trimsamsa") == "वृश्चिक"


def test_varga_method_validation_and_degree_normalization():
    assert divisional_position(360.0, 9, "navamsa")["rashi"] == "मेष"
    try:
        divisional_sign(1.0, 9, "unsupported")
    except ValueError as exc:
        assert "unsupported varga method" in str(exc)
    else:
        raise AssertionError("unsupported varga method was accepted")
