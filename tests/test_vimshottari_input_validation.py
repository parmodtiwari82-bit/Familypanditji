"""Input contract tests for Vimshottari birth calculations."""
from datetime import datetime, timezone

import pytest

from advanced_jyotish import calculate_vimshottari


BIRTH = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)


@pytest.mark.parametrize("bad_moon", [float("nan"), float("inf"), float("-inf"), True, "120.0", None])
def test_vimshottari_rejects_non_finite_or_non_numeric_moon(bad_moon):
    with pytest.raises(ValueError, match="finite number"):
        calculate_vimshottari(BIRTH, bad_moon)


def test_vimshottari_preserves_legacy_naive_local_datetime_support():
    result = calculate_vimshottari(datetime(1982, 1, 1, 0, 30), 120.0)
    assert result["birth_nakshatra"]


@pytest.mark.parametrize("moon", [-720.0, 0.0, 120.5, 359.999999, 720.0])
def test_vimshottari_accepts_finite_longitudes_and_normalizes(moon):
    result = calculate_vimshottari(BIRTH, moon)
    assert result["birth_nakshatra"]
    assert len(result["mahadasha_periods"]) == 9


def test_vimshottari_full_cycle_uses_classical_120_year_lord_order():
    result = calculate_vimshottari(BIRTH, 0.0)
    periods = result["mahadasha_periods"]
    assert [item["lord"] for item in periods] == [
        "Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu",
        "Jupiter", "Saturn", "Mercury",
    ]
    assert sum(item["full_duration_years_approx"] for item in periods) == pytest.approx(120.0)
    assert periods[0]["is_birth_balance"] is True
    assert all(item["is_birth_balance"] is False for item in periods[1:])


@pytest.mark.parametrize("boundary_index,expected_lord", [
    (0, "Ketu"), (1, "Venus"), (2, "Sun"), (3, "Moon"),
    (4, "Mars"), (5, "Rahu"), (6, "Jupiter"), (7, "Saturn"),
    (8, "Mercury"), (9, "Ketu"),
])
def test_vimshottari_nakshatra_boundary_selects_correct_starting_lord(
    boundary_index, expected_lord
):
    boundary = boundary_index * (360.0 / 27.0)
    result = calculate_vimshottari(BIRTH, boundary)
    assert result["birth_nakshatra_lord"] == expected_lord


def test_vimshottari_subperiods_are_contiguous_and_total_parent_duration():
    result = calculate_vimshottari(BIRTH, 0.0)
    first_md = result["mahadasha_periods"][0]
    antardashas = first_md["antardashas"]
    assert len(antardashas) == 9
    assert antardashas[0]["start"] == first_md["full_start"]
    assert antardashas[-1]["end"] == first_md["full_end"]
    for previous, current in zip(antardashas, antardashas[1:]):
        assert previous["end"] == current["start"]
    for antardasha in antardashas:
        pratyantardashas = antardasha["pratyantardashas"]
        assert len(pratyantardashas) == 9
        assert pratyantardashas[0]["start"] == antardasha["start"]
        assert pratyantardashas[-1]["end"] == antardasha["end"]
        for previous, current in zip(pratyantardashas, pratyantardashas[1:]):
            assert previous["end"] == current["start"]
