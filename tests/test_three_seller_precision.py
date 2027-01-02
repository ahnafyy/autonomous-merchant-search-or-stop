import json
from pathlib import Path
from statistics import fmean

import pytest

from scripts.explore_three_sellers import FEES, ranked_gains, replay
from scripts.pricify_screen import report as screen
from scripts.pricify_screen import summarize
from scripts.three_seller_precision import paired, product_counts, report

PANEL = {
    "x": ("vichy", (20, 20, 10)),
    "y": ("cerave", (30, 20, 50)),
    "z": ("eucerin", (45, 32, 30)),
    "w": ("vichy", (100, 20, 30)),
}


def test_contrasts_against_full_enumeration():
    for family in (False, True):
        gains = paired(PANEL, FEES, family=family)
        for fee in FEES:
            means = replay(PANEL, fee, parent=family)["means"]
            for name, a, b in (
                ("order_one", "first", "ranked_first"),
                (f"joint_{fee}", "first", "ranked_adaptive"),
                ("order_two", "two", "ranked_two"),
                (f"uniform_cap_{fee}", "fixed", "adaptive"),
                (f"stop_cap_{fee}", "ranked_fixed", "ranked_adaptive"),
                (f"stop_one_{fee}", "ranked_first", "ranked_adaptive"),
            ):
                assert len(gains[name]) == len(PANEL)
                assert fmean(gains[name]) == pytest.approx(
                    means[a]["cents"] - means[b]["cents"], abs=1.1e-6
                )
            if not family:
                assert gains[f"stop_cap_{fee}"] == ranked_gains(PANEL, fee)


def test_independent_precision_and_floor():
    assert product_counts(10, 2, 0) == 97
    assert product_counts(10, 2, 0.5) > 97
    assert product_counts(10, 1.96, 1) is None
    assert product_counts(10, 1, 1) is None
    with pytest.raises(ValueError):
        product_counts(1, 0, 0)


def test_paired_refits():
    assert report(PANEL, draws=40) == report(PANEL, draws=40)
    with pytest.raises(ValueError):
        paired({"x": PANEL["x"]}, FEES)


def test_report_agrees_with_archived_replay():
    root = Path("research")
    old = json.loads((root / "three-seller-replay.json").read_text())
    results = json.loads((root / "three-seller-precision.json").read_text())["contrasts"]
    for fee, x in old["ranked_fixed_minus_adaptive"].items():
        assert (
            x["percentiles_2_5_and_97_5_cents"] == results["stop_cap_" + fee]["refit_percentiles"]
        )
    for key, field in [("by_brand", "paired_mean"), ("by_family", "family_holdout_mean")]:
        for fee, result in old[key].items():
            m = result["means"]
            assert results["uniform_cap_" + fee][field] == pytest.approx(
                m["fixed"]["cents"] - m["adaptive"]["cents"], abs=1.1e-6
            )


def test_retailer_count_is_not_a_deck(tmp_path):
    def row(n=3, shops=0):
        return dict(
            daily=[
                dict(
                    date="2026-12-27",
                    low=10,
                    low_store="shop",
                    retailers_in_stock=n,
                    shops_in_stock=shops,
                )
            ],
            retailers_in_stock_end=n,
            shops_in_stock_end=shops,
            week_close=10,
            typical_price_end=16,
            part_number="part",
            maker="maker",
            upc="036000291452",
        )

    key = "three_mean_last_reveal_usd_if_complete"
    assert summarize([row()])[key] == 2
    assert summarize([row(4)])[key] is None
    assert summarize([row(shops=1)])[key] is None
    assert summarize([row(), row()])[key] is None
    assert summarize([dict(row(), upc="036000291453")])[key] is None
    with pytest.raises(ValueError):
        summarize([dict(row(), week_close=20)])
    path = tmp_path / "bad.json"
    path.write_bytes(b"{}")
    with pytest.raises(ValueError):
        screen(path)


def test_last_reveal_from_complete_summary():
    """Exact independent check, including ties, for best-of-two continuation rules."""
    from fractions import Fraction
    from itertools import combinations_with_replacement, permutations, product

    # Conditional on a deck, only two continuation probabilities can matter.
    # Vary the unseen maximum and check all six labelled permutations.
    for a, b, d in combinations_with_replacement(range(1, 7), 3):
        for fee, low, mid in product((0, 1, 5), (0, 1, Fraction(1, 2)), (0, 1, Fraction(1, 3))):
            if a == b and low != mid:
                continue
            q = {a: low, b: mid}
            savings = []
            for x, y, z in permutations((a, b, d)):
                kept = min(x, y)
                savings.append(q[kept] * (kept - min(kept, z) - fee))
            assert sum(savings) / Fraction(6) == (mid * (b - a - fee) - 2 * fee * low) / Fraction(3)


def test_more_history_is_not_identified():
    from itertools import permutations

    def net(deck):
        return sum(min(x, y) - min(x, y, z) - 1 for x, y, z in permutations(deck) if max(x, y) > 5)

    assert net((1, 2, 3)) == 0
    assert net((1, 2, 9)) != 0
