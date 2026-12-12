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


def test_sidereal_moon_longitude_is_preserved_and_validated():
    moon = NatalMoon(0, 0, sidereal_longitude_degrees=12.3456789)
    assert moon.sidereal_longitude_degrees == 12.3456789
    # Until an independently sourced degree-sensitive Vashya convention is pinned,
    # retaining the value must not silently alter the existing table score.
    baseline = calculate_ashtakoot(NatalMoon(0, 0), NatalMoon(1, 3))
    with_longitudes = calculate_ashtakoot(
        NatalMoon(0, 0, sidereal_longitude_degrees=12.3456789),
        NatalMoon(1, 3, sidereal_longitude_degrees=45.6789012),
    )
    assert with_longitudes["total_score"] == baseline["total_score"]
    assert [k["score"] for k in with_longitudes["koots"]] == [k["score"] for k in baseline["koots"]]


def test_sidereal_moon_longitude_rejects_invalid_values():
    for value in (-0.001, 360.0, float("nan"), float("inf"), True, "12.5"):
        moon = NatalMoon(0, 0, sidereal_longitude_degrees=value)
        try:
            calculate_ashtakoot(moon, NatalMoon(0, 0))
        except ValueError:
            pass
        else:
            raise AssertionError(f"Invalid sidereal longitude accepted: {value!r}")


def test_sidereal_longitude_must_match_rashi_nakshatra_and_pada():
    invalid = (
        NatalMoon(1, 0, sidereal_longitude_degrees=12.0),
        NatalMoon(0, 1, sidereal_longitude_degrees=12.0),
        NatalMoon(0, 0, nakshatra_pada=2, sidereal_longitude_degrees=2.0),
    )
    for moon in invalid:
        try:
            calculate_ashtakoot(moon, NatalMoon(0, 0))
        except ValueError:
            pass
        else:
            raise AssertionError(f"Inconsistent Moon metadata accepted: {moon!r}")


def test_vashya_uses_sagittarius_15_degree_subdivision():
    # Sagittarius 0–15° is Manava; 15–30° is Chatushpada.
    bride = NatalMoon(2, 5, sidereal_longitude_degrees=71.0)  # Gemini / Manava
    groom_first_half = NatalMoon(8, 18, sidereal_longitude_degrees=250.0)
    groom_second_half = NatalMoon(8, 19, sidereal_longitude_degrees=260.0)
    first = calculate_ashtakoot(groom_first_half, bride)
    second = calculate_ashtakoot(groom_second_half, bride)
    assert first["koots"][1]["score"] == 2.0
    assert second["koots"][1]["score"] == 0.0
    assert "human" in first["koots"][1]["description"]
    assert "quadruped" in second["koots"][1]["description"]


def test_vashya_uses_capricorn_15_degree_subdivision():
    # Capricorn 0–15° is Chatushpada; 15–30° is Jalachara.
    bride = NatalMoon(2, 5, sidereal_longitude_degrees=71.0)  # Gemini / Manava
    cap_first_half = NatalMoon(9, 20, sidereal_longitude_degrees=280.0)
    cap_second_half = NatalMoon(9, 21, sidereal_longitude_degrees=290.0)
    first = calculate_ashtakoot(cap_first_half, bride)
    second = calculate_ashtakoot(cap_second_half, bride)
    assert first["koots"][1]["score"] == 0.0
    assert second["koots"][1]["score"] == 0.5
    assert "quadruped" in first["koots"][1]["description"]
    assert "water" in second["koots"][1]["description"]


def test_vashya_discloses_whole_sign_fallback_when_longitude_missing():
    result = calculate_ashtakoot(NatalMoon(8, 18), NatalMoon(2, 5))
    assert "whole-sign fallback: longitude unavailable" in result["koots"][1]["description"]


def test_vashya_15_degree_boundary_is_half_open_for_both_split_signs():
    from ashtakoot import _vashya_group
    assert _vashya_group(NatalMoon(8, 18, sidereal_longitude_degrees=254.999999)) == "human"
    assert _vashya_group(NatalMoon(8, 19, sidereal_longitude_degrees=255.0)) == "quadruped"
    assert _vashya_group(NatalMoon(9, 20, sidereal_longitude_degrees=284.999999)) == "quadruped"
    assert _vashya_group(NatalMoon(9, 21, sidereal_longitude_degrees=285.0)) == "water"
