import math
import unittest

from scripts.us_live_precision import plan


class TestLivePrecision(unittest.TestCase):
    def test_rank_identity_and_sample_size(self):
        result = plan({"000": 17, "001": 7, "011": 3, "012": 3})
        self.assertEqual(result["development_products"], 30)
        self.assertEqual(result["unique_low_products"], 6)
        self.assertEqual(result["winning_orders"], 12)
        self.assertTrue(math.isclose(result["marginal_win_rate"], 1 / 15))
        scenarios = result["normal_approximation_planning"]
        self.assertEqual(
            [r["iid_products_at_development_rate"] for r in scenarios], [76, 171, 683]
        )
        self.assertEqual(
            [r["iid_products_worst_case_variance"] for r in scenarios], [119, 267, 1068]
        )
        lo, hi = result["iid_wilson_sensitivity_win_rate"]
        self.assertLess(lo, 1 / 15)
        self.assertGreater(hi, 1 / 15)

    def test_invalid_counts(self):
        for bad in (
            {},
            {"000": 0, "001": 0, "011": 0, "012": 0},
            {"000": True, "001": 0, "011": 1, "012": 1},
        ):
            with self.assertRaises(ValueError):
                plan(bad)


if __name__ == "__main__":
    unittest.main()
