"""Illustrative planning for the final-inspection win rate; no new scoring."""

import json
import math
from pathlib import Path
from statistics import NormalDist


def plan(counts: dict[str, int]) -> dict:
    """One product, not one permutation, is the planning unit.

    Exactly three quotes and uniformly random labeled seller order are assumed.
    A unique lowest quote wins if and only if it appears last (one third).
    These calculations ignore shared sellers, dates and selection; they are
    sensitivity scenarios, not prospective sample-size commitments.
    """
    if set(counts) != {"000", "001", "011", "012"} or any(
        type(n) is not int or n < 0 for n in counts.values()
    ):
        raise ValueError("invalid three-quote rank counts")
    n = sum(counts.values())
    if not n:
        raise ValueError("empty product screen")
    unique = counts["011"] + counts["012"]
    p = unique / n
    z = NormalDist().inv_cdf(0.975)
    denominator = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denominator
    radius = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denominator
    scenarios = []
    for half_width in (0.03, 0.02, 0.01):
        # Width here is for the marginal third-quote win rate, p / 3.
        # For rate estimates near zero the normal approximation is poor.
        scale = z**2 / (3 * half_width) ** 2
        scenarios.append(
            {
                "win_rate_half_width": half_width,
                "iid_products_at_development_rate": max(1, math.ceil(scale * p * (1 - p))),
                "iid_products_worst_case_variance": max(1, math.ceil(scale * 0.25)),
            }
        )
    return {
        "development_products": n,
        "unique_low_products": unique,
        "orders": 6 * n,
        "winning_orders": 2 * unique,
        "marginal_win_rate": p / 3,
        "iid_wilson_sensitivity_win_rate": [(center - radius) / 3, (center + radius) / 3],
        "normal_approximation_planning": scenarios,
    }


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("quote_counts.json").read_text())
    print(json.dumps(plan(data["counts"]), indent=2))
