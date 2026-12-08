from datetime import datetime, timezone

import pytest

from advanced_jyotish import calculate_vimshottari


def test_vimshottari_has_nine_antardashas_and_pratyantardashas_per_period():
    birth = datetime(1990, 12, 10, 0, 40)
    result = calculate_vimshottari(birth, 42.5)
    periods = result["mahadasha_periods"]
    assert len(periods) == 9
    assert all(len(md["antardashas"]) == 9 for md in periods)
    assert all(len(ad["pratyantardashas"]) == 9
               for md in periods for ad in md["antardashas"])


def test_vimshottari_identifies_birth_antardasha_and_pratyantardasha():
    birth = datetime(1990, 12, 10, 0, 40)
    result = calculate_vimshottari(birth, 42.5)
    md = next(p for p in result["mahadasha_periods"] if p["active_at_birth"] if "active_at_birth" in p)
    ad = next(p for p in md["antardashas"] if p["active_at_birth"])
    pd = next(p for p in ad["pratyantardashas"] if p["active_at_birth"])
    assert result["birth_period"] == md["lord"]
    assert result["birth_antardasha"] == ad["lord"]
    assert result["birth_pratyantardasha"] == pd["lord"]


def test_complete_future_subperiods_sum_to_parent_duration():
    result = calculate_vimshottari(datetime(1990, 12, 10, 0, 40), 42.5)
    for md in result["mahadasha_periods"][1:]:
        ad_total = sum(p["duration_years_approx"] for p in md["antardashas"])
        assert abs(ad_total - md["duration_years_approx"]) < 0.0001
        for ad in md["antardashas"]:
            pd_total = sum(p["duration_years_approx"] for p in ad["pratyantardashas"])
            assert abs(pd_total - ad["duration_years_approx"]) < 0.0001


def test_advanced_api_returns_birth_subperiods():
    from fastapi.testclient import TestClient
    from main import app

    response = TestClient(app).post("/api/jyotish/advanced", json={
        "birth_date": "1990-12-10", "birth_time": "00:40",
        "latitude": 26.4499, "longitude": 80.3319, "timezone": "Asia/Kolkata"
    })
    assert response.status_code == 200
    data = response.json()["vimshottari"]
    assert data["birth_antardasha"]
    assert data["birth_pratyantardasha"]
    assert len(data["mahadasha_periods"][0]["antardashas"]) == 9


def test_frontend_exposes_birth_subperiods():
    from pathlib import Path

    html = (Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")
    assert "अंतरदशा" in html
    assert "प्रत्यंतरदशा" in html
    assert "birth_pratyantardasha" in html


def test_panchang_ui_displays_estimated_limb_end_times():
    from pathlib import Path

    html = (Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")
    assert "data.limb_ends_at?.tithi" in html
    assert "data.limb_ends_at?.nakshatra" in html
    assert "data.limb_ends_at?.yoga" in html
    assert "data.limb_ends_at?.karana" in html


def test_advanced_jyotish_uses_supplied_ephemeris_and_discloses_limits():
    from advanced_jyotish import calculate_advanced_jyotish

    birth = datetime(1990, 12, 10, 0, 40, tzinfo=timezone.utc)
    supplied = {
        "Sun": 250.0, "Moon": 42.5, "Mars": 120.0, "Mercury": 260.0,
        "Jupiter": 80.0, "Venus": 280.0, "Saturn": 290.0,
        "Rahu": 100.0, "Ketu": 280.0,
    }
    result = calculate_advanced_jyotish(birth, 26.45, 80.33, supplied)
    assert result["calculation"] == (
        "advanced_derivations_from_supplied_ephemeris_with_approximate_lahiri"
    )
    assert "JPL DE440s" in result["accuracy_note_hi"]
    from vedic_calc import ayanamsa_lahiri_approx, norm
    expected_moon = norm(42.5 - ayanamsa_lahiri_approx(birth))
    assert result["navamsa_d9"]["Moon"]["longitude_degrees"] == round(expected_moon, 4)


def test_advanced_jyotish_marks_low_precision_fallback_when_no_override():
    from advanced_jyotish import calculate_advanced_jyotish

    result = calculate_advanced_jyotish(datetime(1990, 12, 10, 0, 40, tzinfo=timezone.utc), 26.45, 80.33)
    assert result["calculation"] == "advanced_derivations_from_low_precision_starter_ephemeris"



def test_birth_mahadasha_exposes_full_cycle_and_remaining_balance_separately():
    birth = datetime(1990, 12, 10, 0, 40)
    result = calculate_vimshottari(birth, 42.5)
    first = result["mahadasha_periods"][0]

    assert first["is_birth_balance"] is True
    assert datetime.fromisoformat(first["start"]) == birth
    assert datetime.fromisoformat(first["full_start"]) < birth
    assert datetime.fromisoformat(first["full_end"]) > birth
    assert first["full_duration_years_approx"] == 10.0
    assert datetime.fromisoformat(first["antardashas"][0]["start"]) == datetime.fromisoformat(first["full_start"])
    antardasha_total = sum(item["duration_years_approx"] for item in first["antardashas"])
    assert abs(antardasha_total - first["full_duration_years_approx"]) < 0.0001


def test_vimshottari_golden_reference_nakshatra_lord_cycle():
    """Golden vectors from the classical 27-nakshatra / 120-year Vimshottari cycle.

    These validate the dasha derivation given a supplied sidereal Moon longitude;
    they do not independently validate the astronomical Moon position or ayanamsa.
    """
    birth = datetime(2000, 1, 1, 0, 0)
    cases = [
        (0.0, "अश्विनी", "Ketu", 7.0),
        (40.0 / 3.0, "भरणी", "Venus", 20.0),
        (80.0 / 3.0, "कृत्तिका", "Sun", 6.0),
        (40.0, "रोहिणी", "Moon", 10.0),
        (160.0 / 3.0, "मृगशिरा", "Mars", 7.0),
        (280.0 / 3.0, "पुष्य", "Saturn", 19.0),
        (320.0, "पूर्वा भाद्रपद", "Jupiter", 16.0),
    ]
    for moon_longitude, nakshatra, lord, years in cases:
        result = calculate_vimshottari(birth, moon_longitude)
        first = result["mahadasha_periods"][0]
        assert result["birth_nakshatra"] == nakshatra
        assert result["birth_nakshatra_lord"] == lord
        assert first["lord"] == lord
        assert first["full_duration_years_approx"] == years
        assert first["is_birth_balance"] is True
        assert first["full_start"] == birth.isoformat()
        assert first["start"] == birth.isoformat()
        assert first["duration_years_approx"] == years
        assert first["antardashas"][0]["start"] == birth.isoformat()
        assert first["antardashas"][0]["active_at_birth"] is True
        assert first["antardashas"][0]["pratyantardashas"][0]["active_at_birth"] is True
        assert result["birth_antardasha"] == first["antardashas"][0]["lord"]
        assert result["birth_pratyantardasha"] == first["antardashas"][0]["pratyantardashas"][0]["lord"]


def test_vimshottari_nakshatra_boundary_changes_lord_on_exact_boundary():
    birth = datetime(2000, 1, 1, 0, 0)
    before = calculate_vimshottari(birth, (40.0 / 3.0) - 1e-8)
    at = calculate_vimshottari(birth, 40.0 / 3.0)
    assert before["birth_nakshatra"] == "अश्विनी"
    assert before["birth_nakshatra_lord"] == "Ketu"
    assert at["birth_nakshatra"] == "भरणी"
    assert at["birth_nakshatra_lord"] == "Venus"



@pytest.mark.parametrize("boundary_index", range(27))
def test_every_nakshatra_boundary_switches_only_at_the_boundary(boundary_index):
    """Check the prior, exact-boundary and following Nakshatra for all 27 spans."""
    from advanced_jyotish import NAKSHATRAS, NAKSHATRA_SPAN

    birth = datetime(2000, 1, 1, 0, 0)
    boundary = boundary_index * 40.0 / 3.0
    previous_index = (boundary_index - 1) % 27

    before = calculate_vimshottari(birth, boundary - 1e-7)
    at = calculate_vimshottari(birth, boundary)
    after = calculate_vimshottari(birth, boundary + 1e-7)

    assert before["birth_nakshatra"] == NAKSHATRAS[previous_index]
    assert at["birth_nakshatra"] == NAKSHATRAS[boundary_index]
    assert after["birth_nakshatra"] == NAKSHATRAS[boundary_index]


def test_vimshottari_lord_sequence_for_all_27_nakshatra_boundaries():
    from advanced_jyotish import DASHA_LORDS, DASHA_YEARS, NAKSHATRA_SPAN
    birth = datetime(2000, 1, 1, 0, 0)
    for index in range(27):
        longitude = index * 40.0 / 3.0
        result = calculate_vimshottari(birth, longitude)
        first = result["mahadasha_periods"][0]
        expected_lord = DASHA_LORDS[index % 9]
        assert result["birth_nakshatra_lord"] == expected_lord
        assert first["lord"] == expected_lord
        # An exact Nakshatra boundary means zero elapsed progress: the full
        # birth Mahadasha must begin at birth, with no floating-point time drift.
        assert first["full_start"] == birth.isoformat()
        assert first["start"] == birth.isoformat()
        assert first["duration_years_approx"] == DASHA_YEARS[expected_lord]
        assert first["antardashas"][0]["start"] == birth.isoformat()


def test_vimshottari_birth_balance_and_full_cycle_dates_are_contiguous():
    birth = datetime(2000, 1, 1, 0, 0)
    for moon in (0.1, 13.3333333333, 42.5, 179.999, 359.9):
        periods = calculate_vimshottari(birth, moon)["mahadasha_periods"]
        assert datetime.fromisoformat(periods[0]["start"]) == birth
        assert periods[0]["end"] == periods[0]["full_end"]
        for previous, following in zip(periods, periods[1:]):
            assert datetime.fromisoformat(previous["end"]) == datetime.fromisoformat(following["start"])
        for md in periods:
            antardashas = md["antardashas"]
            assert antardashas[0]["start"] == md["full_start"]
            assert antardashas[-1]["end"] == md["full_end"]
            total_ad = sum(x["duration_years_approx"] for x in antardashas)
            assert abs(total_ad - md["full_duration_years_approx"]) < 0.0001
            for ad in antardashas:
                pratyantardashas = ad["pratyantardashas"]
                assert pratyantardashas[0]["start"] == ad["start"]
                assert pratyantardashas[-1]["end"] == ad["end"]
                total_pd = sum(x["duration_years_approx"] for x in pratyantardashas)
                assert abs(total_pd - ad["duration_years_approx"]) < 0.0001

def test_vimshottari_progress_is_defined_and_consistent_for_all_nakshatras():
    """Regression: every valid Moon longitude must calculate without NameError."""
    from advanced_jyotish import NAKSHATRA_SPAN

    birth = datetime(2000, 1, 1, 0, 0)
    for index in range(27):
        start = index * NAKSHATRA_SPAN
        result = calculate_vimshottari(birth, start + NAKSHATRA_SPAN * 0.25)
        assert result["birth_nakshatra_lord"]
        assert result["nakshatra_progress_fraction"] == pytest.approx(0.25, abs=1e-14)


@pytest.mark.parametrize("boundary_index", range(1, 27))
def test_vimshottari_immediately_before_nakshatra_boundary_keeps_previous_lord(boundary_index):
    from math import nextafter, inf
    from advanced_jyotish import DASHA_LORDS, NAKSHATRA_SPAN

    birth = datetime(2000, 1, 1, 0, 0)
    boundary = boundary_index * 40.0 / 3.0
    just_before = nextafter(boundary, -inf)
    before = calculate_vimshottari(birth, just_before)
    at = calculate_vimshottari(birth, boundary)
    assert before["birth_nakshatra_lord"] == DASHA_LORDS[(boundary_index - 1) % 9]
    assert at["birth_nakshatra_lord"] == DASHA_LORDS[boundary_index % 9]
    assert before["nakshatra_progress_fraction"] < 1.0
    assert at["nakshatra_progress_fraction"] == 0.0
