from datetime import datetime

import main


def test_kundli_api_includes_jpl_motion_for_each_planet(monkeypatch):
    monkeypatch.setattr(
        main, "resolve_astronomy_engine",
        lambda moment, engine: (
            {"Sun": 10.0, "Moon": 20.0, "Mars": 30.0, "Rahu": 40.0, "Ketu": 220.0},
            {"id": "jpl_de440s_skyfield"},
        ),
    )
    monkeypatch.setattr(main, "resolve_ascendant", lambda *args: 40.0)
    monkeypatch.setattr(
        main, "calculate_kundli",
        lambda *args, **kwargs: {
            "planets": {
                "Sun": {"longitude_degrees": 10.0},
                "Moon": {"longitude_degrees": 20.0},
                "Mars": {"longitude_degrees": 30.0},
                "Rahu": {"longitude_degrees": 40.0},
                "Ketu": {"longitude_degrees": 220.0},
            }
        },
    )
    monkeypatch.setattr(
        main, "calculate_tropical_longitude_speeds",
        lambda *args: {"Sun": 1.0, "Moon": 13.0, "Mars": -0.4, "Rahu": -0.052954, "Ketu": -0.052954},
    )

    result = main.calculate_birth_chart(
        main.BirthChartRequest(
            birth_date="1982-01-01",
            birth_time="00:30",
            latitude=26.45,
            longitude=80.33,
            timezone="Asia/Kolkata",
            engine="jpl",
        )
    )

    assert result["planets"]["Sun"]["motion"] == "direct"
    assert result["planets"]["Moon"]["motion"] == "direct"
    assert result["planets"]["Mars"]["motion"] == "retrograde"
    assert result["planets"]["Mars"]["longitude_speed_degrees_per_day"] == -0.4
    assert result["planets"]["Rahu"]["motion"] == "retrograde"
    assert result["planets"]["Ketu"]["motion"] == "retrograde"
    assert result["motion_calculation"] == "centered_24_hour_apparent_geocentric_longitude_difference"
    assert result["data_retention"] == "not_stored_by_this_endpoint"


def test_approximate_kundli_api_does_not_claim_jpl_motion(monkeypatch):
    monkeypatch.setattr(
        main, "resolve_astronomy_engine",
        lambda moment, engine: (
            {"Sun": 10.0},
            {"id": "approximate"},
        ),
    )
    monkeypatch.setattr(main, "resolve_ascendant", lambda *args: None)
    monkeypatch.setattr(
        main, "calculate_kundli",
        lambda *args, **kwargs: {"planets": {"Sun": {"longitude_degrees": 10.0}}},
    )
    def unexpected_motion(*args):
        raise AssertionError("JPL motion must not run for approximate engine")
    monkeypatch.setattr(main, "calculate_tropical_longitude_speeds", unexpected_motion)

    result = main.calculate_birth_chart(
        main.BirthChartRequest(
            birth_date="1982-01-01",
            birth_time="00:30",
            latitude=26.45,
            longitude=80.33,
            timezone="Asia/Kolkata",
            engine="approximate",
        )
    )

    assert "motion" not in result
    assert "motion_calculation" not in result
