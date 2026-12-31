from fractions import Fraction

import pytest
from autonomous_shopping_optimizer.controls import adaptive_depth, paths
from autonomous_shopping_optimizer.hidden_card_study import fit_empirical_policy
from autonomous_shopping_optimizer.replay import SellerCard, SellerDeck

from scripts.us_wait_replay import (
    charges,
    conditional,
    depth,
    fit,
    last_seller,
    prepare,
    schedules,
    signals,
)

TOKENS = [(83 + 16 * k, 17) for k in range(14)]


def deck(key, prices):
    return SellerDeck(
        key,
        key,
        None,
        key,
        tuple(SellerCard(str(i), str(i), key, x, "USD") for i, x in enumerate(prices)),
    )


def test_overlap_and_parallel_charge_only_exposed_wait():
    rows = schedules([], TOKENS, hour=25.81, seconds=2, slack=4)
    assert rows[2]["wait"] == 0
    assert rows[3]["wait"] == pytest.approx(2 * 25.81 / 3600)
    assert rows[3]["model"] > 3 * rows[1]["model"]
    assert rows[1]["compute"] == pytest.approx(0.00000853335)
    assert rows[1]["model"] == pytest.approx(0.00013875)
    par = schedules([], TOKENS, hour=25.81, seconds=2, parallel=True)
    assert par[3]["wait"] == par[1]["wait"]
    assert par[3]["model"] == pytest.approx(3 * par[1]["model"])
    assert par[3]["api"] == 0.015
    assert charges(par)[0] == 0


def test_max_of_two_independent_draws():
    rows = schedules([1, 3], TOKENS, hour=3600, parallel=True)
    assert rows[2]["wait"] == 2.5
    assert rows[2]["api"] == rows[2]["model"] == 0
    assert rows[2]["compute"] == 2 * rows[1]["compute"]


def test_exact_order_and_marginal_decision():
    cases = last_seller(
        [deck("a", [10, 20, 20]), deck("b", [10, 20, 30]), deck("c", [1, 2, 3, 4])], {"a", "b", "c"}
    )
    assert cases["a"][True] == (2, 20, 2)
    assert set(cases) == {"a", "b"}
    estimates = signals(cases)
    assert estimates["equal"]["mean_gain_cents"] == 10
    assert estimates["different"]["mean_gain_cents"] == 2
    result = conditional(estimates, cases, 2)
    assert result["equal_search"] and not result["different_search"]
    assert result["cents_vs_two"] == pytest.approx(8 / 6)
    assert result["cents_vs_three"] == pytest.approx(0)
    assert conditional(estimates, cases, 12)["cents_vs_two"] == 0


def test_flat_schedule_matches_original_policy():
    sample = [
        deck("a", [100, 100, 101]),
        deck("b", [200, 180, 120]),
        deck("c", [125, 175, 210, 220]),
    ]
    cfg = dict(random_seed=34, permutations_per_product=32, maximum_reveals=14)
    order = list(paths(sample, cfg))
    ref = fit_empirical_policy(
        sample,
        seed=34,
        permutations=32,
        inspection_cost_minor=Fraction(11),
        maximum_reveals=14,
        bin_basis_points=500,
    )
    go, _ = fit(prepare(order), [11 * i for i in range(15)])
    for _, _, n, p in order:
        assert depth(p, go) == adaptive_depth(p, n, ref)
