from datetime import datetime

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

    birth = datetime(1990, 12, 10, 0, 40)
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

    result = calculate_advanced_jyotish(datetime(1990, 12, 10, 0, 40), 26.45, 80.33)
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



def test_all_27_nakshatra_boundaries_follow_the_classical_vimshottari_lord_cycle():
    """Check every exact nakshatra start, not only a selected set of examples."""
    from advanced_jyotish import DASHA_LORDS
    from vedic_calc import NAKSHATRAS

    birth = datetime(2000, 1, 1, 0, 0)
    assert len(NAKSHATRAS) == 27
    assert len(DASHA_LORDS) == 9

    for index, nakshatra in enumerate(NAKSHATRAS):
        longitude = index * (360.0 / 27.0)
        expected_lord = DASHA_LORDS[index % 9]
        result = calculate_vimshottari(birth, longitude)
        just_before = calculate_vimshottari(
            birth, (longitude - 1e-8) % 360.0
        )
        previous_nakshatra = NAKSHATRAS[(index - 1) % 27]
        previous_lord = DASHA_LORDS[(index - 1) % 9]

        assert just_before["birth_nakshatra"] == previous_nakshatra
        assert just_before["birth_nakshatra_lord"] == previous_lord
        assert result["birth_nakshatra"] == nakshatra
        assert result["birth_nakshatra_lord"] == expected_lord
        assert result["mahadasha_periods"][0]["lord"] == expected_lord
        assert result["mahadasha_periods"][0]["active_at_birth"] is True

def test_vimshottari_rejects_non_numeric_and_non_finite_moon_longitudes():
    birth = datetime(2000, 1, 1, 0, 0)
    for invalid in (True, float("nan"), float("inf"), float("-inf"), "12.5"):
        try:
            calculate_vimshottari(birth, invalid)
        except ValueError:
            pass
        else:
            raise AssertionError(f"invalid Moon longitude was accepted: {invalid!r}")

def test_vimshottari_normalizes_equivalent_longitudes_across_full_rotations():
    birth = datetime(2000, 1, 1, 0, 0)
    reference = calculate_vimshottari(birth, 40.0)
    for longitude in (400.0, -320.0, 760.0):
        result = calculate_vimshottari(birth, longitude)
        assert result["birth_nakshatra"] == reference["birth_nakshatra"]
        assert result["birth_nakshatra_lord"] == reference["birth_nakshatra_lord"]
        assert result["nakshatra_progress_fraction"] == reference["nakshatra_progress_fraction"]

def test_user_kanpur_birth_fixture_returns_complete_advanced_kundali():
    """Regression contract for the user's 1982-01-01 00:30 Kanpur test fixture.

    This checks API completeness and provenance only; it is not an independent
    astronomical/Jyotish golden reference for the resulting chart.
    """
    from fastapi.testclient import TestClient
    from main import app

    response = TestClient(app).post("/api/jyotish/advanced", json={
        "birth_date": "1982-01-01",
        "birth_time": "00:30",
        "latitude": 26.4499,
        "longitude": 80.3319,
        "timezone": "Asia/Kolkata",
    })
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["birth_datetime_local"].startswith("1982-01-01T00:30:00")
    assert payload["lagna_sidereal_longitude_degrees"] is not None
    assert payload["navamsa_d9"]["Moon"]["rashi"]
    assert payload["divisional_charts"]["d10_dashamsa"]["Sun"]["rashi"]
    vimshottari = payload["vimshottari"]
    periods = vimshottari["mahadasha_periods"]
    assert len(periods) == 9
    assert all(len(period["antardashas"]) == 9 for period in periods)
    assert all(
        len(antardasha["pratyantardashas"]) == 9
        for period in periods
        for antardasha in period["antardashas"]
    )
    assert sum(period["active_at_birth"] for period in periods) == 1
    assert vimshottari["birth_nakshatra"]
    assert vimshottari["birth_nakshatra_lord"]
    assert vimshottari["birth_period"]
    assert vimshottari["birth_antardasha"]
    assert vimshottari["birth_pratyantardasha"]
    assert payload["data_retention"] == "not_stored_by_this_endpoint"
    assert payload["engine"]["id"] in {"jpl_de440s_skyfield", "free_approximate"}
    assert payload["calculation"] in {"advanced_derivations_from_low_precision_starter_ephemeris", "advanced_derivations_from_supplied_ephemeris_with_approximate_lahiri"}


def test_explicit_approximate_engine_never_calls_jpl(monkeypatch, tmp_path):
    import main

    # Even when a local kernel exists, an explicit approximate request must
    # stay on the dependency-free path and disclose the selected engine.
    kernel = tmp_path / "de440s.bsp"
    kernel.write_bytes(b"test placeholder")
    monkeypatch.setattr(main, "JPL_EPHEMERIS_PATH", kernel)

    def unexpected_jpl_call(*args, **kwargs):
        raise AssertionError("JPL must not be called for engine=approximate")

    monkeypatch.setattr(main, "calculate_tropical_longitudes", unexpected_jpl_call)
    tropical, metadata = main.resolve_astronomy_engine(
        datetime(1982, 1, 1, 0, 30), "approximate"
    )
    assert tropical is None
    assert metadata["id"] == "free_approximate"
    assert metadata["status"] == "approximate"


def test_explicit_jpl_engine_fails_clearly_when_kernel_is_missing(monkeypatch, tmp_path):
    from fastapi.testclient import TestClient
    import main

    missing_kernel = tmp_path / "missing-de440s.bsp"
    monkeypatch.setattr(main, "JPL_EPHEMERIS_PATH", missing_kernel)
    response = TestClient(main.app).post("/api/jyotish/advanced", json={
        "birth_date": "1982-01-01",
        "birth_time": "00:30",
        "latitude": 26.4499,
        "longitude": 80.3319,
        "timezone": "Asia/Kolkata",
        "engine": "jpl",
    })
    assert response.status_code == 503
    assert "JPL ephemeris file not found" in response.json()["detail"]


def test_auto_engine_falls_back_with_explicit_reason_when_jpl_kernel_is_missing(monkeypatch, tmp_path):
    import main

    missing_kernel = tmp_path / "missing-de440s.bsp"
    monkeypatch.setattr(main, "JPL_EPHEMERIS_PATH", missing_kernel)
    tropical, metadata = main.resolve_astronomy_engine(
        datetime(1982, 1, 1, 0, 30), "auto"
    )

    assert tropical is None
    assert metadata["id"] == "free_approximate"
    assert metadata["status"] == "approximate"
    assert metadata["fallback_reason"]
    assert "JPL ephemeris file" in metadata["fallback_reason"]
