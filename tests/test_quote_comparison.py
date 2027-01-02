"""Reconcile the aggregate-only calculation with the historical replay."""

import json
import unittest

from scripts.quote_check import predict, replay
from scripts.quote_comparison import run
from scripts.verify_us_groups import ROOT


class QuoteComparisonTest(unittest.TestCase):
    def test_prediction(self):
        history = [(True, 0), (False, 80)]
        d = predict(history, True, 20)
        self.assertEqual(d["probability"], 0.25)
        self.assertEqual(d["conditional"], 80)
        self.assertEqual(d["expected"], 20)
        self.assertFalse(d["search"])
        self.assertIsNone(predict([(True, 0)], False, 1)["conditional"])
        with self.assertRaises(ValueError):
            predict([], True, 0)

    def test_reconstruction(self):
        result = run()
        inputs = json.loads((ROOT / "scripts/quote_counts.json").read_bytes())
        self.assertEqual(result.pop("counts_input"), inputs)
        self.assertEqual(result, json.loads((ROOT / "research/quote-comparison.json").read_bytes()))
        self.assertEqual(replay(inputs)["calls"], 180)
        with self.assertRaises(ValueError):
            replay(dict(inputs, fee=10))
