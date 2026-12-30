from statistics import fmean

import pytest

from scripts.explore_three_sellers import (
    choose_subset,
    paths,
    rank_sellers,
    ranked_gains,
    refit,
    replay,
    tie_check,
)

PANEL = {
    "a": ("bioderma", (100, 120, 120)),
    "b": ("vichy", (200, 150, 150)),
    "c": ("cerave", (300, 300, 300)),
    "d": ("eucerin", (55, 75, 80)),
}


def test_ties_include_non_savings():
    ties = tie_check(PANEL)["prima+salus"]
    assert ties["ties"] == 3
    assert (ties["third_lower"], ties["third_higher"], ties["third_equal"]) == (1, 1, 1)
    assert ties["mean_gross_gain_cents"] == pytest.approx(20 / 3)


def test_exact_orders_and_closed_form():
    rows = list(paths(PANEL, False))
    assert len(rows) == 6 * len(PANEL)
    for code, (_, p) in PANEL.items():
        lo, mid, hi = sorted(p)
        prefixes = [r[3] for r in rows if r[0] == code]
        assert sum(x[0] for x in prefixes) == 2 * (lo + mid + hi)
        assert sum(x[1] for x in prefixes) == 2 * (2 * lo + mid)
        assert sum(x[2] for x in prefixes) == 6 * lo


def test_no_test_brand_in_ranking_or_cap():
    changed = {**PANEL, "d": ("eucerin", (900, 1, 500))}
    folds = [replay(data, 5)["folds"]["eucerin"] for data in (PANEL, changed)]
    for field in ("order", "subset", "cap", "ranked_cap"):
        assert folds[0][field] == folds[1][field]
    assert replay(PANEL, 5, parent=True)["folds"]["loreal"]["products"] == 2


def test_greedy_order_and_subset():
    train = {"x": ("one", (500, 75, 100)), "y": ("two", (1, 200, 100))}
    assert rank_sellers(train) == (2, 0, 1)
    assert choose_subset(train, 0) == (0, 1)
    assert choose_subset(train, 500) == (2,)


def test_replay_and_resampling():
    for fee in [0, 5, 25, 500]:
        metrics = replay(PANEL, fee)["means"]
        delta = metrics["ranked_fixed"]["cents"] - metrics["ranked_adaptive"]["cents"]
        assert fmean(ranked_gains(PANEL, fee)) == pytest.approx(delta, abs=1e-6)
        assert metrics["ranked_two"]["calls"] == 2
        assert metrics["all"]["calls"] == 3
    assert refit(PANEL, 5, 40) == refit(PANEL, 5, 40)
    with pytest.raises(ValueError, match="two groups"):
        replay({"x": PANEL["a"]}, 0)
