from unittest import TestCase

from agentic_shopping_search_or_stop import fixed_depth_action, ucp_replay_action


class DepthTests(TestCase):
    def test_cap_and_permission(self):
        for seen, allowed, expected in [
            (0, True, "SEARCH"), (1, True, "SEARCH"), (2, True, "STOP"),
            (3, True, "STOP"), (1, False, "STOP"),
        ]:
            self.assertEqual(
                fixed_depth_action(inspected=seen, depth=2, can_inspect=allowed), expected
            )

    def test_reject_invalid_input(self):
        for args in [(-1, 2, True), (True, 2, True), (1, 0, True), (1, 2, 1), (1, 2**53, True)]:
            with self.assertRaises(ValueError):
                fixed_depth_action(inspected=args[0], depth=args[1], can_inspect=args[2])

    def test_workload_and_permit(self):
        args = dict(inspected=2, sellers=5, first_minor=10000, best_minor=10000)
        for scenario, allowed, expected in [
            ("catalog_expansion", True, "SEARCH"),
            ("long_horizon_research_5m", True, "STOP"),
            ("catalog_expansion", False, "STOP"),
        ]:
            self.assertEqual(
                ucp_replay_action(**args, scenario=scenario, can_inspect=allowed), expected
            )
        with self.assertRaises(ValueError):
            ucp_replay_action(**args, scenario="unknown", can_inspect=True)
