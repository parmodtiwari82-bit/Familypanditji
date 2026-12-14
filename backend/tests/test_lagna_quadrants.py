import math
import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from vedic_calc import (
    calculate_kundli,
    nakshatra_pada,
    tropical_ascendant_from_local_sidereal_degrees,
)


class AscendantQuadrantTests(unittest.TestCase):
    def test_equatorial_cardinal_sidereal_angles_keep_correct_quadrants(self):
        # At latitude 0, the four cardinal LST values have unambiguous
        # horizon/ecliptic intersections. The old atan2 argument order
        # returned each answer 180 degrees away.
        cases = ((0.0, 90.0), (90.0, 180.0), (180.0, 270.0), (270.0, 0.0))
        for lst, expected in cases:
            with self.subTest(local_sidereal_degrees=lst):
                actual = tropical_ascendant_from_local_sidereal_degrees(
                    lst, 0.0, 23.439291
                )
                difference = abs((actual - expected + 180.0) % 360.0 - 180.0)
                self.assertLessEqual(difference, 1e-9)

    def test_longitude_wraps_without_changing_quadrant(self):
        base = tropical_ascendant_from_local_sidereal_degrees(90.0, 0.0, 23.439291)
        wrapped = tropical_ascendant_from_local_sidereal_degrees(450.0, 0.0, 23.439291)
        self.assertTrue(math.isclose(base, wrapped, abs_tol=1e-9))

    def test_nakshatra_pada_uses_four_equal_quarters_and_wraps(self):
        span = 360.0 / 27.0
        self.assertEqual(nakshatra_pada(0.0), 1)
        self.assertEqual(nakshatra_pada(span / 4.0), 2)
        self.assertEqual(nakshatra_pada(span / 2.0), 3)
        self.assertEqual(nakshatra_pada(3.0 * span / 4.0), 4)
        self.assertEqual(nakshatra_pada(360.0), 1)

    def test_chart_exposes_pada_for_every_planet_and_lagna(self):
        moment = datetime(2000, 1, 1, 12, 0, tzinfo=ZoneInfo("UTC"))
        chart = calculate_kundli(moment, 0.0, 0.0)
        self.assertIn("nakshatra", chart["lagna"])
        self.assertIn("nakshatra_pada", chart["lagna"])
        self.assertIn(chart["lagna"]["nakshatra_pada"], (1, 2, 3, 4))
        for planet in chart["planets"].values():
            self.assertIn("nakshatra", planet)
            self.assertIn("nakshatra_pada", planet)
            self.assertIn(planet["nakshatra_pada"], (1, 2, 3, 4))

    def test_invalid_latitude_and_non_finite_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            tropical_ascendant_from_local_sidereal_degrees(0.0, 90.0, 23.4)
        with self.assertRaises(ValueError):
            tropical_ascendant_from_local_sidereal_degrees(float("nan"), 0.0, 23.4)


if __name__ == "__main__":
    unittest.main()
