"""Exhaustive contract tests for the offline Ashtakoota scoring core.

These tests validate software invariants only; they do not certify the
astronomical inputs, ayanamsa, or any lineage-specific matching tradition.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ashtakoot import NatalMoon, calculate_ashtakoot


def moon_at(longitude: float) -> NatalMoon:
    """Build internally consistent rashi, nakshatra and pada metadata."""
    nakshatra_width = 360.0 / 27.0
    pada_width = 360.0 / 108.0
    nakshatra = min(26, int(longitude / nakshatra_width))
    pada = min(4, int((longitude % nakshatra_width) / pada_width) + 1)
    return NatalMoon(
        rashi=int(longitude // 30.0),
        nakshatra=nakshatra,
        nakshatra_pada=pada,
        sidereal_longitude_degrees=longitude,
    )


def test_all_108_pada_centres_pairwise_score_invariants():
    """Exercise every pair of nakshatra-pada centres (11,664 combinations)."""
    width = 360.0 / 108.0
    moons = [moon_at((index + 0.5) * width) for index in range(108)]

    for groom in moons:
        for bride in moons:
            result = calculate_ashtakoot(groom, bride)
            assert len(result["koots"]) == 8
            assert [item["max_score"] for item in result["koots"]] == [
                1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0
            ]
            scores = [item["score"] for item in result["koots"]]
            assert all(math.isfinite(score) and score >= 0 for score in scores)
            assert all(
                score <= item["max_score"]
                for score, item in zip(scores, result["koots"])
            )
            assert math.isclose(result["total_score"], sum(scores), abs_tol=1e-9)
            assert 0 <= result["total_score"] <= 36
            assert result["max_score"] == 36.0


@pytest.mark.parametrize(
    ("longitude", "expected_group"),
    [
        (254.999999, "human"),
        (255.0, "quadruped"),
        (284.999999, "quadruped"),
        (285.0, "water"),
    ],
)
def test_vashya_sign_subdivision_boundaries(longitude, expected_group):
    from ashtakoot import _vashya_group

    assert _vashya_group(moon_at(longitude)) == expected_group


@pytest.mark.parametrize(
    "moon",
    [
        NatalMoon(rashi=True, nakshatra=0),
        NatalMoon(rashi=12, nakshatra=0),
        NatalMoon(rashi=0, nakshatra=27),
        NatalMoon(rashi=0, nakshatra=0, nakshatra_pada=0),
        NatalMoon(rashi=0, nakshatra=0, sidereal_longitude_degrees=float("nan")),
        NatalMoon(rashi=0, nakshatra=0, sidereal_longitude_degrees=float("inf")),
        NatalMoon(rashi=1, nakshatra=0, sidereal_longitude_degrees=1.0),
    ],
)
def test_invalid_or_inconsistent_moon_inputs_fail_closed(moon):
    with pytest.raises((TypeError, ValueError)):
        calculate_ashtakoot(moon, NatalMoon(rashi=0, nakshatra=0))


def test_gana_cancellation_is_opt_in_and_does_not_change_raw_score():
    # Taurus Moon: Mrigashira (rakshasa) and Rohini (manushya) have
    # a low raw Gana score while sharing Venus as their rashi lord.
    groom = moon_at(39.0)
    bride = moon_at(41.0)
    default = calculate_ashtakoot(groom, bride)
    opted_in = calculate_ashtakoot(groom, bride, gana_cancellation=True)

    assert default["koots"][5]["score"] == opted_in["koots"][5]["score"]
    assert default["cancellations"] == []
    assert opted_in["koots"][5]["score"] <= 1
    assert any(item.startswith("Gana: same rashi-lord") for item in opted_in["cancellations"])


def test_non_boolean_cancellation_flag_is_rejected():
    with pytest.raises(ValueError):
        calculate_ashtakoot(
            NatalMoon(rashi=0, nakshatra=0),
            NatalMoon(rashi=1, nakshatra=1),
            gana_cancellation=1,
        )
