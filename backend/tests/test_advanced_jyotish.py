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


if __name__ == "__main__":
    unittest.main()
