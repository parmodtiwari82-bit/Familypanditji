"""Structural integrity tests for Vimshottari period nesting and birth activation."""
from datetime import datetime, timezone

import pytest

from advanced_jyotish import calculate_vimshottari


BIRTH = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)


def _dt(value):
    return datetime.fromisoformat(value)


@pytest.mark.parametrize("moon", [0.0, 13.333333333333334, 120.5, 359.999999])
def test_vimshottari_period_tree_is_complete_and_contiguous(moon):
    result = calculate_vimshottari(BIRTH, moon)
    mahadashas = result["mahadasha_periods"]

    assert len(mahadashas) == 9
    assert sum(p["active_at_birth"] for p in mahadashas) == 1
    assert result["birth_period"] == next(p["lord"] for p in mahadashas if p["active_at_birth"])

    for md in mahadashas:
        antardashas = md["antardashas"]
        assert len(antardashas) == 9
        assert _dt(antardashas[0]["start"]) == _dt(md["full_start"])
        assert _dt(antardashas[-1]["end"]) == _dt(md["full_end"])
        assert sum(a["active_at_birth"] for a in antardashas) == (
            1 if _dt(md["full_start"]) <= BIRTH < _dt(md["full_end"]) else 0
        )

        for previous, current in zip(antardashas, antardashas[1:]):
            assert _dt(previous["end"]) == _dt(current["start"])

        for ad in antardashas:
            pratyantardashas = ad["pratyantardashas"]
            assert len(pratyantardashas) == 9
            assert _dt(pratyantardashas[0]["start"]) == _dt(ad["start"])
            assert _dt(pratyantardashas[-1]["end"]) == _dt(ad["end"])
            assert sum(p["active_at_birth"] for p in pratyantardashas) == (
                1 if _dt(ad["start"]) <= BIRTH < _dt(ad["end"]) else 0
            )
            for previous, current in zip(pratyantardashas, pratyantardashas[1:]):
                assert _dt(previous["end"]) == _dt(current["start"])

    assert result["birth_antardasha"]
    assert result["birth_pratyantardasha"]


def test_vimshottari_first_mahadasha_birth_balance_is_not_full_duration():
    result = calculate_vimshottari(BIRTH, 120.5)
    first = result["mahadasha_periods"][0]

    assert first["is_birth_balance"] is True
    assert _dt(first["start"]) == BIRTH
    assert _dt(first["full_start"]) <= BIRTH
    assert first["duration_years_approx"] <= first["full_duration_years_approx"]
