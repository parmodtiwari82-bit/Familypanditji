"""Executed by the repository CI (working directory: backend)."""
from ashtakoot import NatalMoon, calculate_ashtakoot


def test_identical_moon_positions_do_not_force_full_marks():
    result = calculate_ashtakoot(NatalMoon(4, 11), NatalMoon(4, 11))
    assert len(result["koots"]) == 8
    assert result["total_score"] == 28.0
    assert result["koots"][7]["score"] == 0.0
    assert result["doshas"]["nadi"] is True


def test_all_rashi_nakshatra_pairs_are_bounded():
    for br in range(12):
        for bn in range(27):
            for gr in range(12):
                for gn in range(27):
                    result = calculate_ashtakoot(NatalMoon(br, bn), NatalMoon(gr, gn))
                    assert len(result["koots"]) == 8
                    assert result["total_score"] == sum(k["score"] for k in result["koots"])
                    assert 0 <= result["total_score"] <= 36
                    for koot in result["koots"]:
                        assert 0 <= koot["score"] <= koot["max_score"]


def test_directional_varna():
    assert calculate_ashtakoot(NatalMoon(3, 0), NatalMoon(0, 0))["koots"][0]["score"] == 1
    assert calculate_ashtakoot(NatalMoon(2, 0), NatalMoon(3, 0))["koots"][0]["score"] == 0


def test_tara_direction_swap_is_symmetric():
    a = calculate_ashtakoot(NatalMoon(0, 0), NatalMoon(0, 2))
    b = calculate_ashtakoot(NatalMoon(0, 2), NatalMoon(0, 0))
    assert a["koots"][2]["score"] == b["koots"][2]["score"]


def test_nadi_same_sign_different_stars_keeps_raw_score():
    result = calculate_ashtakoot(NatalMoon(2, 5), NatalMoon(2, 6))
    assert result["koots"][7]["score"] == 0
    # Keep the raw dosha visible; exception is disclosed separately, never
    # silently converted into points or erased from the underlying score.
    assert result["doshas"]["nadi"] is True
    assert result["parihara"]["nadi_exception_reported"] is True
    assert any("raw score remains 0/8" in item for item in result["cancellations"])


def test_nadi_same_star_different_signs_keeps_raw_score():
    result = calculate_ashtakoot(NatalMoon(0, 2), NatalMoon(1, 2))
    assert result["koots"][7]["score"] == 0
    assert result["doshas"]["nadi"] is True
    assert result["parihara"]["nadi_exception_reported"] is True
    assert any("different rashis" in item for item in result["cancellations"])


def test_different_pada_exception_is_not_silently_applied():
    result = calculate_ashtakoot(
        NatalMoon(1, 3, nakshatra_pada=1),
        NatalMoon(1, 3, nakshatra_pada=2),
    )
    assert result["koots"][7]["score"] == 0
    assert result["doshas"]["nadi"] is True
    assert "different pada noted" in result["koots"][7]["description"]


def test_bhakoot_raw_dosha_and_friendship_cancellation():
    raw = calculate_ashtakoot(NatalMoon(0, 0), NatalMoon(5, 0))
    assert raw["koots"][6]["score"] == 0
    cancelled = calculate_ashtakoot(NatalMoon(0, 0), NatalMoon(7, 0))
    assert cancelled["koots"][6]["score"] == 0
    assert cancelled["parihara"]["bhakoot_cancellation_reported"] is True
    assert any(item.startswith("Bhakoot:") for item in cancelled["cancellations"])


def test_gana_cancellation_is_opt_in():
    boy, girl = NatalMoon(0, 1), NatalMoon(7, 17)
    raw = calculate_ashtakoot(boy, girl)
    opted = calculate_ashtakoot(boy, girl, gana_cancellation=True)
    assert raw["koots"][5]["score"] == 0
    assert opted["koots"][5]["score"] == 0
    assert opted["parihara"]["gana_cancellation_reported"] is True
    assert any(item.startswith("Gana:") for item in opted["cancellations"])


def test_invalid_inputs_are_rejected():
    for moon in (NatalMoon(12, 0), NatalMoon(0, 27), NatalMoon(True, 0), NatalMoon(0, False)):
        try:
            calculate_ashtakoot(moon, NatalMoon(0, 0))
        except ValueError:
            pass
        else:
            raise AssertionError(f"Invalid Moon input accepted: {moon!r}")
