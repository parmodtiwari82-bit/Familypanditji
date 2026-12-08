import pytest

from bhava_chalit import calculate_sripati_bhavas, sripati_house_number


def test_sripati_equal_quadrants_have_expected_madhyas_and_boundaries():
    bhavas = calculate_sripati_bhavas(90.0, 0.0)
    assert [item["madhya"] for item in bhavas] == pytest.approx(
        [90, 120, 150, 180, 210, 240, 270, 300, 330, 0, 30, 60]
    )
    assert [item["start_sandhi"] for item in bhavas] == pytest.approx(
        [75, 105, 135, 165, 195, 225, 255, 285, 315, 345, 15, 45]
    )


def test_sripati_houses_are_opposite_in_pairs():
    bhavas = calculate_sripati_bhavas(113.25, 8.5)
    for index in range(6):
        opposite = bhavas[index + 6]
        assert (opposite["madhya"] - bhavas[index]["madhya"]) % 360 == pytest.approx(180)
        assert (opposite["start_sandhi"] - bhavas[index]["start_sandhi"]) % 360 == pytest.approx(180)
        assert (opposite["end_sandhi"] - bhavas[index]["end_sandhi"]) % 360 == pytest.approx(180)


def test_sripati_assigns_madhya_to_its_own_house():
    bhavas = calculate_sripati_bhavas(113.25, 8.5)
    for item in bhavas:
        assert sripati_house_number(item["madhya"], bhavas) == item["number"]


def test_sripati_sandhi_belongs_to_following_house():
    bhavas = calculate_sripati_bhavas(113.25, 8.5)
    for index, item in enumerate(bhavas):
        expected = (index + 1) % 12 + 1
        assert sripati_house_number(item["end_sandhi"], bhavas) == expected


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), True, "90", None])
def test_sripati_rejects_invalid_angles(bad):
    with pytest.raises(ValueError, match="finite number"):
        calculate_sripati_bhavas(bad, 0.0)
    with pytest.raises(ValueError, match="finite number"):
        calculate_sripati_bhavas(0.0, bad)


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), True, "90", None])
def test_sripati_house_assignment_rejects_invalid_planet_longitude(bad):
    bhavas = calculate_sripati_bhavas(90.0, 0.0)
    with pytest.raises(ValueError, match="finite number"):
        sripati_house_number(bad, bhavas)


def test_sripati_rejects_malformed_house_list():
    with pytest.raises(ValueError, match="exactly 12"):
        sripati_house_number(10.0, [])
