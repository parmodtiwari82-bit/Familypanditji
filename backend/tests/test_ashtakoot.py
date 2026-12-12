import unittest
from ashtakoot import NatalMoon, calculate_ashtakoot

class AshtakootTests(unittest.TestCase):
    def test_identical_moon_positions_score_28_due_to_nadi_dosha(self):
        result = calculate_ashtakoot(NatalMoon(4, 11), NatalMoon(4, 11))
        self.assertEqual(result["total_score"], 28)
        self.assertEqual(result["koots"][7]["score"], 0)
        self.assertTrue(result["doshas"]["nadi"])
        self.assertEqual(len(result["koots"]), 8)
        self.assertEqual([x["max_score"] for x in result["koots"]], [1,2,3,4,5,6,7,8])

    def test_all_36_by_36_moon_index_pairs_are_bounded(self):
        # Every rashi/nakshatra pair can occur in this compact API contract.
        for br in range(12):
            for bn in range(27):
                for gr in range(12):
                    for gn in range(27):
                        result = calculate_ashtakoot(NatalMoon(br,bn), NatalMoon(gr,gn))
                        self.assertEqual(len(result["koots"]), 8)
                        self.assertAlmostEqual(result["total_score"], sum(k["score"] for k in result["koots"]))
                        self.assertGreaterEqual(result["total_score"], 0)
                        self.assertLessEqual(result["total_score"], 36)
                        for k in result["koots"]:
                            self.assertGreaterEqual(k["score"], 0)
                            self.assertLessEqual(k["score"], k["max_score"])

    def test_directional_varna(self):
        groom_higher = calculate_ashtakoot(NatalMoon(3,0), NatalMoon(0,0))
        groom_lower = calculate_ashtakoot(NatalMoon(2,0), NatalMoon(3,0))
        self.assertEqual(groom_higher["koots"][0]["score"], 1)
        self.assertEqual(groom_lower["koots"][0]["score"], 0)

    def test_tara_half_points_and_directionality(self):
        result = calculate_ashtakoot(NatalMoon(0,0), NatalMoon(0,2))
        self.assertIn(result["koots"][2]["score"], (1.5,3.0))
        swapped = calculate_ashtakoot(NatalMoon(0,2), NatalMoon(0,0))
        self.assertEqual(result["koots"][2]["score"], swapped["koots"][2]["score"])

    def test_nadi_same_star_same_sign_is_not_automatically_cancelled(self):
        result = calculate_ashtakoot(NatalMoon(0,0), NatalMoon(0,0))
        self.assertEqual(result["koots"][7]["score"], 0)
        self.assertTrue(result["doshas"]["nadi"])
        self.assertFalse(any(x.startswith("Nadi:") for x in result["cancellations"]))

    def test_nadi_same_sign_different_stars_is_not_scored_back(self):
        # Both stars are Adi Nadi and both fall within Gemini in this fixture.
        result = calculate_ashtakoot(NatalMoon(2,5), NatalMoon(2,6))
        self.assertEqual(result["koots"][7]["score"], 0)
        self.assertTrue(result["doshas"]["nadi"])
        self.assertTrue(result["parihara"]["nadi_exception_reported"])
        self.assertIn("raw score remains 0/8", result["cancellations"][0])

    def test_nadi_same_star_different_rashis_is_not_scored_back(self):
        # Krittika spans Aries and Taurus and belongs to Antya Nadi.
        result = calculate_ashtakoot(NatalMoon(0,2), NatalMoon(1,2))
        self.assertEqual(result["koots"][7]["score"], 0)
        self.assertTrue(result["doshas"]["nadi"])
        self.assertTrue(result["parihara"]["nadi_exception_reported"])
        self.assertIn("different rashis", result["cancellations"][0])

    def test_nadi_different_pada_exception_is_disclosed_but_not_assumed(self):
        result = calculate_ashtakoot(
            NatalMoon(1,3,nakshatra_pada=1),
            NatalMoon(1,3,nakshatra_pada=2),
        )
        self.assertEqual(result["koots"][7]["score"], 0)
        self.assertTrue(result["doshas"]["nadi"])
        self.assertIn("different pada noted", result["koots"][7]["description"])

    def test_bhakoot_dosha_and_lord_friendship_cancellation(self):
        raw = calculate_ashtakoot(NatalMoon(0,0), NatalMoon(5,0))
        self.assertEqual(raw["koots"][6]["score"], 0)
        cancelled = calculate_ashtakoot(NatalMoon(0,0), NatalMoon(7,0))
        self.assertEqual(cancelled["koots"][6]["score"], 0)
        self.assertTrue(cancelled["doshas"]["bhakoot"])
        self.assertTrue(cancelled["parihara"]["bhakoot_cancellation_reported"])
        self.assertTrue(any("raw score remains 0/7" in x for x in cancelled["cancellations"]))

    def test_gana_cancellation_is_opt_in(self):
        boy, girl = NatalMoon(0,1), NatalMoon(7,17)
        raw = calculate_ashtakoot(boy,girl)
        opted = calculate_ashtakoot(boy,girl,gana_cancellation=True)
        self.assertEqual(raw["koots"][5]["score"], 0)
        self.assertEqual(opted["koots"][5]["score"], 0)
        self.assertTrue(opted["doshas"]["gana"])
        self.assertTrue(opted["parihara"]["gana_cancellation_reported"])
        self.assertIn("raw score remains 0/6", opted["cancellations"][0])

    def test_invalid_indices_and_boolean_rejected(self):
        for moon in (NatalMoon(12,0), NatalMoon(0,27), NatalMoon(True,0), NatalMoon(0,False)):
            with self.assertRaises(ValueError):
                calculate_ashtakoot(moon,NatalMoon(0,0))

    def test_optional_chart_data_validated(self):
        with self.assertRaises(ValueError):
            calculate_ashtakoot(NatalMoon(0,0,lagna_rashi=12),NatalMoon(0,0))
        with self.assertRaises(ValueError):
            calculate_ashtakoot(NatalMoon(0,0,navamsa_rashi=-1),NatalMoon(0,0))
        with self.assertRaises(ValueError):
            calculate_ashtakoot(NatalMoon(0,0,nakshatra_pada=5),NatalMoon(0,0))

if __name__ == "__main__":
    unittest.main()


def test_navamsa_sign_mapping_for_all_sign_modalities():
    from advanced_jyotish import divisional_sign
    expected_starts = {
        0: "मेष", 1: "मकर", 2: "तुला",
        3: "कर्क", 4: "मेष", 5: "मकर",
        6: "तुला", 7: "कर्क", 8: "मेष",
        9: "मकर", 10: "तुला", 11: "कर्क",
    }
    for rashi, expected in expected_starts.items():
        assert divisional_sign(rashi * 30.0 + 0.001, 9, "navamsa") == expected
    assert divisional_sign(0.0, 9, "navamsa") == "मेष"
    assert divisional_sign(30.0, 9, "navamsa") == "मकर"
    assert divisional_sign(60.0, 9, "navamsa") == "तुला"
