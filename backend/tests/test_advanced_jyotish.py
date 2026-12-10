"""Regression tests for Vimshottari ephemeris provenance."""
from datetime import datetime, timezone
import unittest

from advanced_jyotish import calculate_vimshottari


class VimshottariProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.birth = datetime(1982, 1, 1, 0, 30, tzinfo=timezone.utc)

    def test_low_precision_path_is_labelled(self):
        result = calculate_vimshottari(self.birth, 42.5)
        self.assertEqual(
            result["calculation"],
            "vimshottari_dates_from_low_precision_moon_longitude",
        )

    def test_supplied_ephemeris_path_is_labelled(self):
        result = calculate_vimshottari(self.birth, 42.5, uses_supplied_ephemeris=True)
        self.assertEqual(
            result["calculation"],
            "vimshottari_dates_from_supplied_ephemeris_moon_longitude_with_approximate_lahiri_ayanamsa",
        )

    def test_period_tree_contains_birth_periods(self):
        result = calculate_vimshottari(self.birth, 42.5)
        self.assertEqual(len(result["mahadasha_periods"]), 9)
        self.assertTrue(result["birth_period"])
        self.assertTrue(result["birth_antardasha"])
        self.assertTrue(result["birth_pratyantardasha"])


    def test_exact_nakshatra_boundary_advances_to_next_lord(self):
        # 13°20' sidereal longitude is the start of Bharani (Venus).
        result = calculate_vimshottari(self.birth, 360.0 / 27.0)
        self.assertEqual(result["birth_nakshatra"], "भरणी")
        self.assertEqual(result["birth_nakshatra_lord"], "Venus")
        self.assertAlmostEqual(result["nakshatra_progress_fraction"], 0.0, places=6)

    def test_longitude_wraps_at_360_degrees(self):
        at_zero = calculate_vimshottari(self.birth, 0.0)
        at_full_circle = calculate_vimshottari(self.birth, 360.0)
        self.assertEqual(at_zero["birth_nakshatra"], at_full_circle["birth_nakshatra"])
        self.assertEqual(at_zero["birth_period"], at_full_circle["birth_period"])

    def test_non_finite_and_boolean_moon_longitudes_are_rejected(self):
        for invalid in (float("nan"), float("inf"), -float("inf"), True):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    calculate_vimshottari(self.birth, invalid)

    def test_mahadasha_periods_are_contiguous_and_positive(self):
        result = calculate_vimshottari(self.birth, 42.5)
        periods = result["mahadasha_periods"]
        self.assertEqual(len(periods), 9)
        for period in periods:
            self.assertLess(
                datetime.fromisoformat(period["start"]),
                datetime.fromisoformat(period["end"]),
            )
        for previous, following in zip(periods, periods[1:]):
            self.assertEqual(previous["end"], following["start"])


    def test_navamsa_starts_follow_movable_fixed_dual_rules(self):
        from advanced_jyotish import navamsa_sign
        self.assertEqual(navamsa_sign(0.0), "मेष")       # movable: same sign
        self.assertEqual(navamsa_sign(30.0), "मकर")      # fixed: ninth sign
        self.assertEqual(navamsa_sign(60.0), "तुला")     # dual: fifth sign
        self.assertEqual(navamsa_sign(90.0), "कर्क")     # movable: same sign
        self.assertEqual(navamsa_sign(120.0), "मेष")     # fixed: ninth sign

    def test_navamsa_rejects_invalid_longitudes(self):
        from advanced_jyotish import navamsa_sign
        for invalid in (float("nan"), float("inf"), True, "12"):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    navamsa_sign(invalid)


    def test_advanced_chart_includes_lagna_and_planets_in_d9(self):
        from advanced_jyotish import calculate_advanced_jyotish
        from vedic_calc import ayanamsa_lahiri_approx
        ayan = ayanamsa_lahiri_approx(self.birth)
        tropical = {
            name: ayan
            for name in ("Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn")
        }
        result = calculate_advanced_jyotish(
            self.birth, 26.45, 80.35,
            tropical_override=tropical,
            ascendant_sidereal_override=0.0,
        )
        self.assertEqual(result["lagna_sidereal_longitude_degrees"], 0.0)
        self.assertEqual(result["navamsa_d9"]["Lagna"]["rashi"], "मेष")
        self.assertEqual(result["navamsa_d9"]["Moon"]["rashi"], "मेष")
        self.assertIn("d10_dashamsa", result["divisional_charts"])
        self.assertIn("vimshottari", result)


if __name__ == "__main__":
    unittest.main()
