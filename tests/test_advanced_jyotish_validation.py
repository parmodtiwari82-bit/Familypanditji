"""Direct-call validation for advanced Jyotish calculations."""
from datetime import datetime, timezone

import pytest

from advanced_jyotish import calculate_advanced_jyotish


BIRTH = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)


@pytest.mark.parametrize("latitude", [True, float("nan"), float("inf"), "26.4", None, -90.1, 90.1])
def test_advanced_jyotish_rejects_invalid_latitude(latitude):
    with pytest.raises(ValueError):
        calculate_advanced_jyotish(BIRTH, latitude, 80.3)


@pytest.mark.parametrize("longitude", [True, float("nan"), float("-inf"), "80.3", None, -180.1, 180.1])
def test_advanced_jyotish_rejects_invalid_longitude(longitude):
    with pytest.raises(ValueError):
        calculate_advanced_jyotish(BIRTH, 26.4, longitude)


@pytest.mark.parametrize("override", [{}, [], {"Moon": float("nan")}, {"Moon": True},
                                      {"Moon": "12.5"}, {" ": 12.5}])
def test_advanced_jyotish_rejects_malformed_tropical_positions(override):
    with pytest.raises(ValueError):
        calculate_advanced_jyotish(BIRTH, 26.4, 80.3, tropical_override=override)


def test_advanced_jyotish_requires_moon_for_vimshottari():
    with pytest.raises(ValueError, match="include Moon"):
        calculate_advanced_jyotish(
            BIRTH, 26.4, 80.3, tropical_override={"Sun": 280.0}
        )


@pytest.mark.parametrize("ascendant", [True, float("nan"), float("inf"), "15", None])
def test_advanced_jyotish_rejects_invalid_sidereal_ascendant(ascendant):
    if ascendant is None:
        return
    with pytest.raises(ValueError):
        calculate_advanced_jyotish(
            BIRTH, 26.4, 80.3, tropical_override={"Moon": 100.0},
            ascendant_sidereal_override=ascendant,
        )


def test_advanced_jyotish_accepts_valid_minimal_moon_override():
    result = calculate_advanced_jyotish(
        BIRTH, 26.4, 80.3, tropical_override={"Moon": 100.0},
        ascendant_sidereal_override=15.0,
    )
    assert result["lagna_sidereal_longitude_degrees"] == 15.0
    assert result["vimshottari"]["birth_nakshatra"]


def test_advanced_jyotish_uses_same_sidereal_lagna_for_d9_and_vargas():
    from vedic_calc import ayanamsa_lahiri_approx
    from advanced_jyotish import navamsa_sign, divisional_sign

    tropical = {"Sun": 280.0, "Moon": 100.0, "Mars": 210.0}
    tropical_ascendant = 100.0
    sidereal_ascendant = (tropical_ascendant - ayanamsa_lahiri_approx(BIRTH)) % 360.0
    result = calculate_advanced_jyotish(
        BIRTH, 26.45, 80.33,
        tropical_override=tropical,
        ascendant_sidereal_override=sidereal_ascendant,
    )

    lagna_d9 = result["navamsa_d9"]["Lagna"]
    assert lagna_d9["longitude_degrees"] == pytest.approx(
        sidereal_ascendant, abs=0.000051
    )
    assert lagna_d9["rashi"] == navamsa_sign(sidereal_ascendant)
    assert result["divisional_charts"]["d9_navamsa"]["Lagna"]["rashi"] == navamsa_sign(
        sidereal_ascendant
    )
    assert result["divisional_charts"]["d9_navamsa"]["Moon"]["rashi"] == divisional_sign(
        (tropical["Moon"] - ayanamsa_lahiri_approx(BIRTH)) % 360.0, 9, "navamsa"
    )
    assert result["vimshottari"]["birth_nakshatra"]


def test_advanced_jyotish_rejects_naive_birth_datetime():
    naive_birth = datetime(1982, 1, 1, 0, 30)
    with pytest.raises(ValueError, match="timezone-aware"):
        calculate_advanced_jyotish(
            naive_birth, 26.45, 80.33,
            tropical_override={"Moon": 100.0},
        )


def test_vimshottari_periods_conserve_duration_and_have_contiguous_boundaries():
    from datetime import datetime
    from advanced_jyotish import calculate_vimshottari, YEAR_DAYS

    result = calculate_vimshottari(BIRTH, 123.456)
    periods = result["mahadasha_periods"]
    assert len(periods) == 9
    assert sum(item["full_duration_years_approx"] for item in periods) == pytest.approx(120.0)

    def days_between(start, end):
        return (datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds() / 86400.0

    for index, period in enumerate(periods):
        if index:
            assert period["start"] == periods[index - 1]["end"]
        antardashas = period["antardashas"]
        assert len(antardashas) == 9
        assert antardashas[0]["start"] == period["full_start"]
        assert days_between(antardashas[0]["start"], antardashas[-1]["end"]) == pytest.approx(
            period["full_duration_years_approx"] * YEAR_DAYS, abs=0.01
        )
        for sub_index, antardasha in enumerate(antardashas):
            if sub_index:
                assert antardasha["start"] == antardashas[sub_index - 1]["end"]
            pratyantardashas = antardasha["pratyantardashas"]
            assert len(pratyantardashas) == 9
            assert pratyantardashas[0]["start"] == antardasha["start"]
            assert days_between(pratyantardashas[0]["start"], pratyantardashas[-1]["end"]) == pytest.approx(
                days_between(antardasha["start"], antardasha["end"]), abs=0.01
            )
            assert sum(item["active_at_birth"] for item in pratyantardashas) <= 1


def test_vimshottari_assigns_all_exact_nakshatra_boundaries_to_new_lord():
    from advanced_jyotish import calculate_vimshottari, DASHA_LORDS
    from vedic_calc import NAKSHATRAS

    span = 360.0 / 27.0
    for index in range(27):
        boundary = index * span
        result = calculate_vimshottari(BIRTH, boundary)
        assert result["birth_nakshatra"] == NAKSHATRAS[index]
        assert result["birth_nakshatra_lord"] == DASHA_LORDS[index % 9]
        assert result["nakshatra_progress_fraction"] == pytest.approx(0.0, abs=1e-8)


def test_advanced_jyotish_carries_same_lagna_into_d60_chart():
    from advanced_jyotish import divisional_sign

    tropical = {"Sun": 280.0, "Moon": 100.0, "Mars": 210.0}
    sidereal_ascendant = 179.876543
    result = calculate_advanced_jyotish(
        BIRTH, 26.45, 80.33,
        tropical_override=tropical,
        ascendant_sidereal_override=sidereal_ascendant,
    )
    d60_lagna = result["divisional_charts"]["d60_shashtiamsa"]["Lagna"]
    expected = divisional_sign(sidereal_ascendant, 60, "shashtiamsa")
    assert d60_lagna["rashi"] == expected
    assert d60_lagna["source_longitude_degrees"] == pytest.approx(
        sidereal_ascendant, abs=0.000051
    )
