"""Deterministic regression tests for the Family Pandit Ji kundali calculations.

These tests verify mathematical invariants and API contracts, not astrological
accuracy against an external ephemeris or a regional Panchang.
Run from the repository root:
    PYTHONPATH=backend python -m unittest discover -s backend/tests -v
"""
from __future__ import annotations

import unittest
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from vedic_calc import (
    NAKSHATRAS, SIGNS, ayanamsa_lahiri_approx, calculate_kundli,
    calculate_panchang, calculate_panchang_day, jd, mean_node_longitudes, norm, parse_local_datetime,
    tropical_longitudes, solar_event,
)
from advanced_jyotish import (
    DASHA_LORDS, DASHA_YEARS, calculate_advanced_jyotish,
    calculate_divisional_charts, calculate_vimshottari, divisional_sign,
    navamsa_sign,
)


class CoreAstronomyTests(unittest.TestCase):
    def setUp(self):
        self.birth = datetime(1982, 1, 1, 0, 30, tzinfo=ZoneInfo("Asia/Kolkata"))

    def test_julian_date_uses_utc_for_equivalent_instants(self):
        india = datetime(2026, 12, 9, 12, 0, tzinfo=ZoneInfo("Asia/Kolkata"))
        utc = india.astimezone(ZoneInfo("UTC"))
        self.assertAlmostEqual(jd(india), jd(utc), places=9)

    def test_longitude_normalization_handles_negative_and_multiple_turns(self):
        self.assertEqual(norm(-1), 359)
        self.assertEqual(norm(721), 1)

    def test_lahiri_approximation_is_finite_and_increases_slowly(self):
        first = ayanamsa_lahiri_approx(self.birth)
        later = ayanamsa_lahiri_approx(self.birth + timedelta(days=365.2425 * 10))
        self.assertTrue(20 < first < 30)
        self.assertGreater(later, first)
        self.assertLess(later - first, 0.2)

    def test_datetime_parser_rejects_dst_gap_and_ambiguous_wall_time(self):
        with self.assertRaisesRegex(ValueError, "does not exist"):
            parse_local_datetime("2024-03-10", "02:30", "America/New_York")
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            parse_local_datetime("2024-11-03", "01:30", "America/New_York")
        valid = parse_local_datetime("2024-11-03", "03:30", "America/New_York")
        self.assertEqual(valid.utcoffset(), timedelta(hours=-5))

    def test_approximate_panchang_transition_uses_elapsed_utc_time_across_dst(self):
        from unittest.mock import patch
        from vedic_calc import _next_limb_transition
        local_start = datetime(2024, 3, 10, 0, 30, tzinfo=ZoneInfo("America/New_York"))
        boundary_utc = local_start.astimezone(timezone.utc) + timedelta(hours=2)

        def fake_indices(moment):
            return {"tithi": 0 if moment.astimezone(timezone.utc) < boundary_utc else 1}

        with patch("vedic_calc._panchang_indices", side_effect=fake_indices):
            transition = datetime.fromisoformat(_next_limb_transition(local_start, "tithi"))
        elapsed = (transition.astimezone(timezone.utc) - local_start.astimezone(timezone.utc)).total_seconds()
        self.assertAlmostEqual(elapsed, 7200, delta=2)
        self.assertEqual(transition.hour, 3)  # 00:30 EST + 2 elapsed hours = 03:30 EDT

    def test_ayanamsa_and_mean_node_models_publish_explicit_provenance(self):
        from vedic_calc import ayanamsa_metadata, mean_node_metadata, mean_obliquity_degrees
        self.assertEqual(ayanamsa_metadata()["status"], "approximate_not_authoritative_lahiri")
        self.assertEqual(mean_node_metadata()["true_node"], False)
        self.assertTrue(20 < mean_obliquity_degrees(self.birth) < 25)

    def test_tropical_longitudes_contains_nine_classical_points(self):
        positions = tropical_longitudes(self.birth)
        expected = {"Sun", "Moon", "Mercury", "Venus", "Mars",
                    "Jupiter", "Saturn", "Rahu", "Ketu"}
        self.assertTrue(expected.issubset(positions))
        for value in positions.values():
            self.assertTrue(0 <= value < 360)

    def test_tropical_positions_use_the_same_j2000_mean_node_epoch(self):
        rahu, ketu = mean_node_longitudes(self.birth)
        positions = tropical_longitudes(self.birth)
        self.assertAlmostEqual(positions["Rahu"], rahu, places=10)
        self.assertAlmostEqual(positions["Ketu"], ketu, places=10)
    def test_mean_nodes_are_exactly_opposite(self):
        rahu, ketu = mean_node_longitudes(self.birth)
        self.assertAlmostEqual(norm(ketu - rahu), 180.0, places=8)

    def test_solar_event_preserves_utc_date_rollover_for_eastern_longitudes(self):
        # Tokyo sunrise on the local civil date occurs on the previous UTC date.
        event = datetime.fromisoformat(
            solar_event(date(2026, 12, 9), 35.6762, 139.6503, True)
        )
        self.assertEqual(event.utcoffset(), timedelta(0))
        self.assertEqual(event.date(), date(2026, 12, 8))

    def test_solar_event_preserves_utc_date_rollover_for_western_longitudes(self):
        # Honolulu sunset on the local civil date occurs on the next UTC date.
        event = datetime.fromisoformat(
            solar_event(date(2026, 12, 9), 21.3099, -157.8581, False)
        )
        self.assertEqual(event.utcoffset(), timedelta(0))
        self.assertEqual(event.date(), date(2026, 12, 10))

    def test_datetime_parser_preserves_timezone_and_rejects_invalid_values(self):
        parsed = parse_local_datetime("1982-01-01", "00:30", "Asia/Kolkata")
        self.assertEqual(parsed.utcoffset(), timedelta(hours=5, minutes=30))
        with self.assertRaises(ValueError):
            parse_local_datetime("1982-02-30", "00:30", "Asia/Kolkata")
        with self.assertRaises(ValueError):
            parse_local_datetime("1982-01-01", "25:61", "Asia/Kolkata")
        with self.assertRaises(ValueError):
            parse_local_datetime("1982-01-01", "00:30", "Not/A_Timezone")


class ChartInvariantTests(unittest.TestCase):
    def setUp(self):
        self.birth = datetime(1982, 1, 1, 0, 30, tzinfo=ZoneInfo("Asia/Kolkata"))
        self.positions = tropical_longitudes(self.birth)

    def test_kundli_has_twelve_ordered_whole_sign_houses(self):
        chart = calculate_kundli(self.birth, 26.4499, 80.3319)
        self.assertEqual(len(chart["houses"]), 12)
        self.assertEqual([h["number"] for h in chart["houses"]], list(range(1, 13)))
        self.assertTrue(all(h["rashi"] in SIGNS for h in chart["houses"]))
        self.assertIn(chart["lagna"]["rashi"], SIGNS)
        self.assertTrue(chart["accuracy_note_hi"])

    def test_every_planet_house_matches_its_sign_offset_from_lagna(self):
        chart = calculate_kundli(self.birth, 26.4499, 80.3319)
        lagna_index = SIGNS.index(chart["lagna"]["rashi"])
        for name, planet in chart["planets"].items():
            expected_house = ((SIGNS.index(planet["rashi"]) - lagna_index) % 12) + 1
            self.assertEqual(planet["house"], expected_house)
            self.assertIn(name, chart["houses"][expected_house - 1]["planets"])

    def test_chart_and_panchang_reject_invalid_coordinates_and_ephemeris(self):
        for function in (calculate_kundli, calculate_panchang):
            with self.subTest(function=function.__name__):
                with self.assertRaisesRegex(ValueError, "latitude"):
                    function(self.birth, 91, 80.3319)
                with self.assertRaisesRegex(ValueError, "longitude"):
                    function(self.birth, 26.4499, float("nan"))
                with self.assertRaisesRegex(ValueError, "Sun and Moon"):
                    function(self.birth, 26.4499, 80.3319, tropical_override={"Sun": 10.0})
                with self.assertRaisesRegex(ValueError, "finite number"):
                    function(self.birth, 26.4499, 80.3319,
                             tropical_override={"Sun": 10.0, "Moon": float("inf")})
                with self.assertRaisesRegex(ValueError, "non-empty mapping"):
                    function(self.birth, 26.4499, 80.3319, tropical_override={})

    def test_chart_and_panchang_reject_naive_datetime(self):
        naive = datetime(1982, 1, 1, 0, 30)
        for function in (calculate_kundli, calculate_panchang):
            with self.subTest(function=function.__name__):
                with self.assertRaisesRegex(ValueError, "valid timezone"):
                    function(naive, 26.4499, 80.3319)

    def test_kundli_rejects_nonfinite_ascendant_override(self):
        with self.assertRaisesRegex(ValueError, "ascendant longitude"):
            calculate_kundli(self.birth, 26.4499, 80.3319,
                             ascendant_tropical_override=float("nan"))

    def test_daily_panchang_uses_local_sunrise_as_day_reference(self):
        result = calculate_panchang_day(
            date(2026, 12, 9), "Asia/Kolkata", 26.4499, 80.3319,
            tropical_override=self.positions,
            sunrise_local_override="2026-12-09T06:25:00+05:30",
            use_provided_sunrise=True,
        )
        self.assertEqual(result["day_boundary"]["rule"], "local_sunrise")
        self.assertEqual(result["day_boundary"]["status"], "provided_ephemeris_local_sunrise")
        self.assertEqual(result["day_boundary"]["reference_instant"], "2026-12-09T06:25:00+05:30")
        self.assertEqual(set(result["panchang_limbs"]), {"tithi", "vara", "nakshatra", "yoga", "karana"})

    def test_daily_panchang_marks_no_sunrise_local_noon_fallback(self):
        result = calculate_panchang_day(
            date(2026, 12, 9), "Asia/Kolkata", 26.4499, 80.3319,
            tropical_override=self.positions,
            use_provided_sunrise=True,
        )
        self.assertEqual(result["day_boundary"]["status"], "provided_ephemeris_no_sunrise_local_noon_fallback")
        self.assertEqual(result["day_boundary"]["reference_instant"], "2026-12-09T12:00:00+05:30")

    def test_panchang_fields_are_in_valid_ranges(self):
        result = calculate_panchang(self.birth, 26.4499, 80.3319)
        self.assertIn(result["tithi"], __import__("vedic_calc").TITHIS)
        self.assertIn(result["nakshatra"], NAKSHATRAS)
        self.assertIn(result["yoga"], __import__("vedic_calc").YOGAS)
        self.assertIn(result["karana"], __import__("vedic_calc").KARANAS)
        self.assertEqual(result["date"], "1982-01-01")


class VargaAndDashaTests(unittest.TestCase):
    def setUp(self):
        self.birth = datetime(1982, 1, 1, 0, 30, tzinfo=ZoneInfo("Asia/Kolkata"))
        self.positions = tropical_longitudes(self.birth)

    def test_navamsa_maps_all_signs_and_nine_padas(self):
        for sign_index in range(12):
            for pada in range(9):
                longitude = sign_index * 30 + pada * (30 / 9) + 0.001
                self.assertIn(navamsa_sign(longitude), SIGNS)

    def test_divisional_chart_rejects_unsupported_methods_and_bad_divisions(self):
        with self.assertRaisesRegex(ValueError, "unsupported varga method"):
            divisional_sign(10, 9, "unsupported")
        with self.assertRaisesRegex(ValueError, "hora requires division 2"):
            divisional_sign(10, 3, "hora")
        with self.assertRaisesRegex(ValueError, "drekkana requires division 3"):
            divisional_sign(10, 2, "drekkana")
        with self.assertRaisesRegex(ValueError, "division 2"):
            divisional_sign(10, True, "hora")
        with self.assertRaises(ValueError):
            navamsa_sign(float("nan"))

    def test_selected_vargas_return_each_input_planet(self):
        charts = calculate_divisional_charts({"Sun": 10.0, "Moon": 220.0, "Lagna": 90.0})
        self.assertEqual(set(charts), {
            "d1_rashi", "d2_hora", "d3_drekkana", "d4_chaturthamsa",
            "d7_saptamsa", "d9_navamsa", "d10_dashamsa", "d12_dwadasamsa",
            "d16_shodashamsa", "d20_vimshamsa", "d24_siddhamsa",
            "d27_bhamsa", "d30_trimsamsa", "d40_khavedamsa",
            "d45_akshavedamsa", "d60_shashtiamsa",
        })
        for chart in charts.values():
            self.assertEqual(set(chart), {"Sun", "Moon", "Lagna"})
            self.assertTrue(all(item["rashi"] in SIGNS for item in chart.values()))

    def test_vimshottari_mahadasha_sequence_is_contiguous(self):
        result = calculate_vimshottari(self.birth, 125.0)
        periods = result["mahadasha_periods"]
        self.assertEqual(len(periods), 9)
        self.assertEqual(result["birth_nakshatra"], NAKSHATRAS[int(125 * 27 / 360)])
        self.assertEqual(sum(DASHA_YEARS.values()), 120)
        for previous, current in zip(periods, periods[1:]):
            self.assertEqual(previous["end"], current["start"])
        self.assertTrue(any(item["active_at_birth"] for item in periods))
        self.assertIn(result["birth_period"], DASHA_LORDS)
        self.assertIn(result["birth_antardasha"], DASHA_LORDS)
        self.assertIn(result["birth_pratyantardasha"], DASHA_LORDS)

    def test_vimshottari_boundary_longitudes_stay_in_valid_nakshatra_range(self):
        for longitude in (0.0, 360 / 27, 180.0, 359.999999):
            result = calculate_vimshottari(self.birth, longitude)
            self.assertIn(result["birth_nakshatra"], NAKSHATRAS)
            self.assertGreaterEqual(result["nakshatra_progress_fraction"], 0)
            self.assertLessEqual(result["nakshatra_progress_fraction"], 1)

    def test_vimshottari_nested_periods_are_contiguous_and_cover_parent(self):
        result = calculate_vimshottari(self.birth, 125.0)
        for mahadasha in result["mahadasha_periods"]:
            antardashas = mahadasha["antardashas"]
            self.assertEqual(len(antardashas), 9)
            for previous, current in zip(antardashas, antardashas[1:]):
                self.assertEqual(previous["end"], current["start"])
            md_start = datetime.fromisoformat(mahadasha["full_start"])
            md_end = datetime.fromisoformat(mahadasha["full_end"])
            self.assertEqual(datetime.fromisoformat(antardashas[0]["start"]), md_start)
            self.assertEqual(datetime.fromisoformat(antardashas[-1]["end"]), md_end)
            for antardasha in antardashas:
                pratyantardashas = antardasha["pratyantardashas"]
                self.assertEqual(len(pratyantardashas), 9)
                for previous, current in zip(pratyantardashas, pratyantardashas[1:]):
                    self.assertEqual(previous["end"], current["start"])
                self.assertEqual(
                    datetime.fromisoformat(pratyantardashas[0]["start"]),
                    datetime.fromisoformat(antardasha["start"]),
                )
                self.assertEqual(
                    datetime.fromisoformat(pratyantardashas[-1]["end"]),
                    datetime.fromisoformat(antardasha["end"]),
                )
        birth_md = next(p for p in result["mahadasha_periods"] if p["active_at_birth"])
        self.assertEqual(sum(1 for p in result["mahadasha_periods"] if p["active_at_birth"]), 1)
        birth_ad = [p for p in birth_md["antardashas"] if p["active_at_birth"]]
        self.assertEqual(len(birth_ad), 1)
        birth_pd = [p for p in birth_ad[0]["pratyantardashas"] if p["active_at_birth"]]
        self.assertEqual(len(birth_pd), 1)

    def test_advanced_engine_preserves_naive_datetime_compatibility_and_validates_coordinates(self):
        naive = datetime(1982, 1, 1, 0, 30)
        result = calculate_advanced_jyotish(naive, 26.4499, 80.3319)
        self.assertIn("Lagna", result["navamsa_d9"])
        with self.assertRaisesRegex(ValueError, "latitude"):
            calculate_advanced_jyotish(self.birth, 91.0, 80.3319, tropical_override=self.positions)
        with self.assertRaisesRegex(ValueError, "longitude"):
            calculate_advanced_jyotish(self.birth, 26.4499, 181.0, tropical_override=self.positions)

    def test_advanced_engine_rejects_incomplete_or_nonfinite_ephemeris_positions(self):
        with self.assertRaisesRegex(ValueError, "include Moon"):
            calculate_advanced_jyotish(self.birth, 26.4499, 80.3319, tropical_override={"Sun": 10.0})
        with self.assertRaisesRegex(ValueError, "finite number"):
            calculate_advanced_jyotish(self.birth, 26.4499, 80.3319, tropical_override={"Moon": float("nan")})
        with self.assertRaisesRegex(ValueError, "finite number"):
            calculate_advanced_jyotish(self.birth, 26.4499, 80.3319, tropical_override={"Moon": True})

    def test_advanced_engine_rejects_invalid_sidereal_lagna_override(self):
        with self.assertRaisesRegex(ValueError, "finite number"):
            calculate_advanced_jyotish(
                self.birth, 26.4499, 80.3319,
                tropical_override=self.positions,
                ascendant_sidereal_override=float("inf"),
            )

    def test_advanced_engine_uses_location_aware_lagna_without_override(self):
        result = calculate_advanced_jyotish(self.birth, 26.4499, 80.3319)
        base = calculate_kundli(self.birth, 26.4499, 80.3319)
        self.assertAlmostEqual(
            result["lagna_sidereal_longitude_degrees"],
            base["lagna"]["longitude_degrees"], places=3,
        )
        self.assertIn("Lagna", result["navamsa_d9"])
        self.assertIn("Lagna", result["divisional_charts"]["d10_dashamsa"])

    def test_advanced_engine_accepts_supplied_positions_and_lagna(self):
        tropical = dict(self.positions)
        result = calculate_advanced_jyotish(
            self.birth, 26.4499, 80.3319,
            tropical_override=tropical,
            ascendant_sidereal_override=123.456,
        )
        self.assertAlmostEqual(result["lagna_sidereal_longitude_degrees"], 123.456, places=3)
        self.assertIn("Moon", result["navamsa_d9"])
        self.assertIn("Lagna", result["navamsa_d9"])
        self.assertIn("d10_dashamsa", result["divisional_charts"])
        self.assertIn("mahadasha_periods", result["vimshottari"])
        self.assertIn("approximate", result["calculation"])


if __name__ == "__main__":
    unittest.main()
