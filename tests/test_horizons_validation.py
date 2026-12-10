import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from validate_ephemeris_horizons import _parse_horizons_longitude, circular_difference_degrees


def test_horizons_csv_parser_extracts_quantity_31_longitude():
    payload = {
        "result": """Target body name: Sun (10)
Date__(UT)__HR:MN, , , ObsEcLon, ObsEcLat,
$$SOE
1981-Dec-31 19:00:00.000, , , 280.123456789, -0.0000123,
$$EOE
"""
    }
    assert _parse_horizons_longitude(payload) == 280.123456789


def test_horizons_csv_parser_rejects_error_or_missing_quantity_labels():
    try:
        _parse_horizons_longitude({"error": "bad target"})
    except RuntimeError as exc:
        assert "bad target" in str(exc)
    else:
        raise AssertionError("Horizons API error was ignored")

    try:
        _parse_horizons_longitude({"result": "$$SOE\n1,2\n$$EOE"})
    except RuntimeError as exc:
        assert "quantity 31" in str(exc)
    else:
        raise AssertionError("unlabelled coordinates were accepted")


def test_circular_longitude_difference_handles_zero_degree_wrap():
    assert abs(circular_difference_degrees(359.999, 0.001) - 0.002) < 1e-9
    assert circular_difference_degrees(20.0, 20.0) == 0.0
