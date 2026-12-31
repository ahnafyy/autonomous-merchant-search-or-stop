"""Cost attribution, calibrated-cap isolation and aggregate replay."""
import io
import unittest

from scripts.model_cost_replay import RATES, cost, evaluate, write_report
from scripts.verify_us_groups import ROOT, historical


class ModelCostReplayTest(unittest.TestCase):
    def test_published_rates_and_delay(self):
        self.assertEqual(RATES["gpt-6.3-astra"], RATES["claude-fable-5-2"])
        fees = cost(RATES["gpt-6.3-astra"], (8000, 1500), 25.81, 2, 0.005)
        self.assertAlmostEqual(fees["model"], 12.4)
        self.assertAlmostEqual(fees["wait"], 1.4338888889)
        self.assertAlmostEqual(sum(fees.values()), 14.3347422222)
        free = cost(RATES["gpt-6.3-astra"], (8000, 1500), 0, 2, 0)
        self.assertEqual(free["wait"], 0)
        self.assertEqual(free["tool"], 0)

    def test_cap_does_not_use_own_product(self):
        d = {"expected_saving_minor": 3, "best_minor": 1000}
        # Only the held out first product has a large observed gain.
        a, b, c = evaluate([[(d, 100)], [(d, 0)], [(d, 0)]], 10)
        self.assertEqual(a[4], 0)  # cap two, other products have no gains
        self.assertEqual(b[4], 1)
        self.assertEqual(c[4], 1)
        self.assertEqual(a[0], 0)
        self.assertEqual(b[2], 10)

    def test_historical_reproduction(self):
        panel = historical()["ucp_reference_checked"]
        self.assertEqual(len(panel), 30)
        stream = io.StringIO()
        write_report(panel, stream)
        self.assertEqual(stream.getvalue(), (ROOT / "research/model-cost-replay.csv").read_text())
        self.assertEqual(len(stream.getvalue().splitlines()), 486)
