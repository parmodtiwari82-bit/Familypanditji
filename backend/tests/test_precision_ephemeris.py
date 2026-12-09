"""Validation and safety tests for the optional local JPL DE440s adapter.

These tests do not assert ephemeris accuracy; they verify deterministic
preconditions, timezone handling, node conventions and safe failure behavior.
"""
from __future__ import annotations

import unittest
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

from precision_ephemeris import (
    calculate_tropical_ascendant,
    calculate_tropical_longitudes,
    mean_node_longitudes,
    to_sidereal_longitudes,
)


class PrecisionEphemerisValidationTests(unittest.TestCase):
    def setUp(self):
        self.moment = datetime(1982, 1, 1, 0, 30, tzinfo=ZoneInfo("Asia/Kolkata"))

    def test_mean_nodes_are_opposite_and_timezone_invariant(self):
        rahu, ketu = mean_node_longitudes(self.moment)
        utc_rahu, utc_ketu = mean_node_longitudes(self.moment.astimezone(timezone.utc))
        self.assertAlmostEqual(rahu, utc_rahu, places=10)
        self.assertAlmostEqual(ketu, utc_ketu, places=10)
        self.assertAlmostEqual((ketu - rahu) % 360.0, 180.0, places=10)

    def test_sidereal_conversion_normalizes_all_values_and_adds_nodes(self):
        result = to_sidereal_longitudes({"Sun": 361.0, "Moon": -1.0}, self.moment)
        self.assertEqual(set(result), {"Sun", "Moon", "Rahu", "Ketu"})
        self.assertTrue(all(0.0 <= value < 360.0 for value in result.values()))
        self.assertAlmostEqual((result["Ketu"] - result["Rahu"]) % 360.0, 180.0, places=8)

    def test_ephemeris_functions_reject_naive_datetime(self):
        naive = datetime(1982, 1, 1, 0, 30)
        with TemporaryDirectory() as directory:
            kernel = Path(directory) / "de440s.bsp"
            kernel.touch()
            with self.assertRaisesRegex(ValueError, "timezone-aware"):
                calculate_tropical_longitudes(naive, kernel)
            with self.assertRaisesRegex(ValueError, "timezone-aware"):
                calculate_tropical_ascendant(naive, 26.4499, 80.3319, kernel)

    def test_ephemeris_functions_reject_dates_outside_kernel_coverage(self):
        outside = datetime(1800, 1, 1, tzinfo=timezone.utc)
        with TemporaryDirectory() as directory:
            kernel = Path(directory) / "de440s.bsp"
            kernel.touch()
            with self.assertRaisesRegex(ValueError, "supports dates"):
                calculate_tropical_longitudes(outside, kernel)
            with self.assertRaisesRegex(ValueError, "supports dates"):
                calculate_tropical_ascendant(outside, 26.4499, 80.3319, kernel)

    def test_ephemeris_functions_fail_clearly_when_kernel_missing(self):
        missing = "/definitely/not/a/real/de440s.bsp"
        with self.assertRaisesRegex(FileNotFoundError, "not found"):
            calculate_tropical_longitudes(self.moment, missing)
        with self.assertRaisesRegex(FileNotFoundError, "not found"):
            calculate_tropical_ascendant(self.moment, 26.4499, 80.3319, missing)

    def test_ascendant_rejects_invalid_coordinates_before_skyfield_load(self):
        with TemporaryDirectory() as directory:
            kernel = Path(directory) / "de440s.bsp"
            kernel.touch()
            with self.assertRaisesRegex(ValueError, "latitude/longitude"):
                calculate_tropical_ascendant(self.moment, 91.0, 0.0, kernel)
            with self.assertRaisesRegex(ValueError, "latitude/longitude"):
                calculate_tropical_ascendant(self.moment, 0.0, 181.0, kernel)


if __name__ == "__main__":
    unittest.main()
