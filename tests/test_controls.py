from unittest import TestCase

from autonomous_shopping_optimizer.controls import compare, threshold_depth
from autonomous_shopping_optimizer.hidden_card_study import EmpiricalPolicy
from autonomous_shopping_optimizer.replay import SellerCard, SellerDeck


def deck(sku, price):
    cards = tuple(SellerCard(s, s, sku, price, "USD") for s in "abc")
    return SellerDeck(sku, sku, None, sku, cards)


class ControlTests(TestCase):
    def setUp(self):
        self.policy = EmpiricalPolicy("test", frozenset(), 500)
        self.config = {
            "maximum_reveals": 2,
            "permutations_per_product": 3,
            "threshold_basis_points": [8000, 10000],
            "random_seed": 1,
            "bootstrap_replicates": 100,
        }

    def test_threshold_inclusive_and_capped(self):
        self.assertEqual(threshold_depth([100, 80, 60], 8000), 2)
        self.assertEqual(threshold_depth([100, 81, 81], 8000), 3)

    def test_overlap_rejected(self):
        with self.assertRaises(ValueError):
            compare([deck("a", 100)], [deck("a", 200)], self.config, 5, self.policy, 1)

    def test_equal_cluster_weights_and_cost_units(self):
        held = [deck("b", 100), deck("b", 100), deck("c", 300)]
        args = ([deck("a", 250)], held, self.config, 10, self.policy, 1)
        result = compare(*args)
        self.assertEqual(result, compare(*args))
        self.assertEqual(result["clusters"], 2)
        self.assertEqual(result["fixed_k"], 1)
        arms = result["arms"]
        self.assertAlmostEqual(arms["adaptive"]["usd"], 2.1)
        self.assertAlmostEqual(arms["search_all"]["usd"], 2.2)
        self.assertEqual(arms["search_all"]["reveals"], 2)
        self.assertEqual(arms["fixed"]["ci"], [0, 0])
        self.assertEqual(arms["oracle"]["delta"], 0)
