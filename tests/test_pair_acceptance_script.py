from pathlib import Path
import sys

# CI runs pytest from backend/, so add the repository root explicitly.
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from tools.kundali_pair_acceptance import birth_payload


def test_private_acceptance_payload_uses_runtime_values_only():
    payload = birth_payload(
        "2000-02-03", "14:15", 12.5, 77.6, "Asia/Kolkata", "jpl"
    )
    assert payload == {
        "birth_date": "2000-02-03",
        "birth_time": "14:15",
        "latitude": 12.5,
        "longitude": 77.6,
        "timezone": "Asia/Kolkata",
        "engine": "jpl",
    }

import pytest
from tools.kundali_pair_acceptance import validate_match_response


def _valid_pair_response():
    names = ("Varna", "Vashya", "Tara", "Yoni", "Graha Maitri", "Gana", "Bhakoot", "Nadi")
    maxima = (1, 2, 3, 4, 5, 6, 7, 8)
    koots = [
        {"name": name, "score": float(cap), "max_score": float(cap)}
        for name, cap in zip(names, maxima)
    ]
    engine = {"id": "jpl_de440s_skyfield"}
    return {
        "koots": koots,
        "total_score": 36.0,
        "max_score": 36.0,
        "groom": {"moon_sidereal_longitude_degrees": 123.4},
        "bride": {"moon_sidereal_longitude_degrees": 234.5},
        "calculation_provenance": {
            "vedic_certification": False,
            "ayanamsa_status": "not_independently_validated",
            "astronomy_engine_by_person": {"groom": engine, "bride": engine},
        },
        "calculation_status": "computed_from_local_chart_engine_not_vedic_certified",
        "data_retention": "not_stored_by_this_endpoint",
    }


def test_pair_acceptance_validator_accepts_complete_consistent_response():
    validate_match_response(_valid_pair_response())


@pytest.mark.parametrize("mutation", [
    lambda result: result.update(total_score=37.0),
    lambda result: result.update(total_score=float("nan")),
    lambda result: result["koots"][0].update(score=1.5),
    lambda result: result["koots"][0].update(max_score=0.5),
    lambda result: result["koots"].pop(),
    lambda result: result["koots"][0].update(name="Wrong"),
    lambda result: result.update(data_retention="stored"),
    lambda result: result["calculation_provenance"].update(vedic_certification=True),
    lambda result: result["calculation_provenance"].update(ayanamsa_status="verified"),
    lambda result: result["groom"].update(moon_sidereal_longitude_degrees=360.0),
    lambda result: result["calculation_provenance"]["astronomy_engine_by_person"].pop("bride"),
])
def test_pair_acceptance_validator_rejects_incomplete_or_unsafe_response(mutation):
    result = _valid_pair_response()
    mutation(result)
    with pytest.raises(ValueError):
        validate_match_response(result)

def test_pair_acceptance_main_prints_validated_report(monkeypatch, capsys):
    import json
    from tools import kundali_pair_acceptance as acceptance

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps(_valid_pair_response()).encode("utf-8")

    monkeypatch.setattr(
        "sys.argv",
        [
            "kundali_pair_acceptance.py",
            "--groom-date", "2000-01-01",
            "--groom-time", "12:00",
            "--bride-date", "2000-01-02",
            "--bride-time", "13:00",
            "--latitude", "26.4499",
            "--longitude", "80.3319",
        ],
    )
    monkeypatch.setattr(acceptance, "urlopen", lambda *args, **kwargs: FakeResponse())

    assert acceptance.main() == 0
    report = json.loads(capsys.readouterr().out)
    assert report["status"] == "local_pair_acceptance_response_validated"
    assert report["total_score"] == 36.0
    assert len(report["koots"]) == 8
