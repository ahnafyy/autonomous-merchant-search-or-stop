from dataclasses import replace

import pytest
from autonomous_shopping_optimizer.prospective import Schedule
from autonomous_shopping_optimizer.replay import SellerCard, SellerDeck

from scripts.plan_reviewed_precision import Scenario, _owners_for_wave, simulate

CFG = {"permutations_per_product": 4, "maximum_reveals": 4, "random_seed": 3}


def deck(pid, prices):
    return SellerDeck(
        f"isbn13:{pid}@2026-12-23::development-v1",
        pid,
        None,
        pid,
        tuple(
            SellerCard(f"seller{i}", f"owner{i}", str(i), price, "USD")
            for i, price in enumerate(prices)
        ),
    )


def test_flat_prices_and_total_outage():
    decks = [deck("a", [100, 100, 100]), deck("b", [500, 500, 500])]
    args = (decks, [(4, 8)], CFG, Schedule(5, 0), "usd")
    clear = simulate(*args, Scenario(1, 0, 0, 0), replicates=50, seed=10)[0]
    assert clear["conditional_simulation_range"] == [0, 0]
    assert clear["mean_retained_calibration"] == 4
    assert clear["mean_retained_evaluation"] == 8
    assert clear["simulated_feasibility"] == 1
    failed = simulate(*args, Scenario(1, 1, 0, 0), replicates=50, seed=10)[0]
    assert failed["conditional_simulation_range"] is None
    assert failed["feasible_replicates"] == 0


def test_shared_owners_and_reproducibility():
    import math
    import random

    factors = _owners_for_wave(
        ["owner0", "owner1"],
        {"owner0": math.log(2), "owner1": math.log(0.5)},
        Scenario(1, 0, 1, 0),
        random.Random(10),
    )
    assert factors == {"owner0": 2, "owner1": 0.5}
    decks = [deck("a", [100, 300, 700]), deck("b", [100, 500, 500, 200])]
    args = (decks, [(4, 8), (7, 11)], CFG, Schedule(12, 4, 2), "normalized")
    scenario = Scenario(0.8, 0.1, 0.05, 0.10)
    result = simulate(*args, scenario, replicates=50, seed=10)
    assert result == simulate(*args, scenario, replicates=50, seed=10)
    assert all(0 < r["simulated_feasibility"] < 1 for r in result)


def test_excludes_duplicate_products_and_non_development_decks():
    a = deck("a", [100, 100, 100])
    invalid = [a, replace(a, deck_id="a@2026-12-24::development-v1")]
    with pytest.raises(ValueError, match="distinct"):
        simulate(
            invalid,
            [(4, 8)],
            CFG,
            Schedule(5, 0),
            "usd",
            Scenario(1, 0, 0, 0),
            replicates=50,
            seed=2,
        )
