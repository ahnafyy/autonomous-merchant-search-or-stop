"""The additional baseline is fitted on other products and reproducible."""

import json
import unittest

from scripts.live_forecast_audit import audit, run
from scripts.verify_us_groups import ROOT


class LiveForecastAuditTest(unittest.TestCase):
    def test_cross_fitted_unconditional_baseline(self):
        panel = {"a": [(100, 100, 90)], "b": [(100, 90, 90)]}
        result = audit(panel, 1)
        # Product a has a unique low price (2/6 wins), b has no wins.
        # The baseline forecasts zero for a and 1/3 for b.
        self.assertAlmostEqual(result["unconditional_brier"], 2 / 9, places=6)
        self.assertEqual(result["products"], 2)

    def test_historical_reproduction(self):
        expected = json.loads((ROOT / "research/live-forecast-audit.json").read_bytes())
        self.assertEqual(run(), expected)
