"""Regression tests for Panchang limb indexing.

These tests exercise boundary arithmetic and label selection only. They do not
validate the underlying ephemeris, Lahiri ayanamsa, sunrise model, or regional
Panchang conventions against an independent astronomical reference.
"""
import vedic_calc


def _limbs(monkeypatch, sun, moon):
    monkeypatch.setattr(vedic_calc, "ayanamsa_lahiri_approx", lambda _moment: 0.0)
    return vedic_calc._panchang_indices(
        object(), tropical_override={"Sun": sun, "Moon": moon}
    )


def test_tithi_and_karana_indices_change_at_exact_angular_boundaries(monkeypatch):
    before = _limbs(monkeypatch, 0.0, 11.999999)
    at_tithi = _limbs(monkeypatch, 0.0, 12.0)
    at_karana = _limbs(monkeypatch, 0.0, 6.0)

    assert before["tithi"] == 0
    assert at_tithi["tithi"] == 1
    assert at_karana["karana"] == 1
    assert at_tithi["karana"] == 2


def test_tithi_wraps_at_new_moon_and_full_moon_boundaries(monkeypatch):
    new_moon = _limbs(monkeypatch, 200.0, 200.0)
    just_before_wrap = _limbs(monkeypatch, 359.0, 358.999999)

    assert new_moon["tithi"] == 0
    assert just_before_wrap["tithi"] == 29


def test_nakshatra_index_uses_sidereal_moon_longitude(monkeypatch):
    width = 360.0 / 27.0
    before = _limbs(monkeypatch, 0.0, width - 1e-7)
    at_boundary = _limbs(monkeypatch, 0.0, width)

    assert before["nakshatra"] == 0
    assert at_boundary["nakshatra"] == 1


def test_yoga_index_wraps_after_twenty_seven_yogas(monkeypatch):
    before = _limbs(monkeypatch, 359.999999, 0.0)
    at_first = _limbs(monkeypatch, 0.0, 0.0)
    at_second = _limbs(monkeypatch, 0.0, 360.0 / 27.0)

    assert before["yoga"] == 26
    assert at_first["yoga"] == 0
    assert at_second["yoga"] == 1


def test_panchang_karana_labels_cover_all_sixty_half_tithis(monkeypatch):
    from datetime import datetime
    from zoneinfo import ZoneInfo

    moment = datetime(2026, 12, 6, 12, 0, tzinfo=ZoneInfo("Asia/Kolkata"))
    monkeypatch.setattr(vedic_calc, "tropical_longitudes", lambda _moment: {
        "Sun": 0.0, "Moon": 0.0,
    })
    monkeypatch.setattr(vedic_calc, "ayanamsa_lahiri_approx", lambda _moment: 0.0)
    monkeypatch.setattr(vedic_calc, "solar_event", lambda *_args: None)
    monkeypatch.setattr(vedic_calc, "_next_limb_transition", lambda *_args: None)

    result = vedic_calc.calculate_panchang(moment, 26.4499, 80.3319)

    assert result["tithi"] == vedic_calc.TITHIS[0]
    assert result["karana"] == "किंस्तुघ्न"
    assert result["transition_times_status"] == "estimated_low_precision"
    assert result["calculation"] == "free_low_precision_astronomical_approximation"
