from itertools import product

import pytest
from autonomous_shopping_optimizer.prospective import (
    Schedule,
    _apply,
    _cap,
    _fit,
    _state,
    compare_reviewed,
    compare_reviewed_design,
    plan_precision,
    validate_split,
)
from autonomous_shopping_optimizer.replay import SellerCard, SellerDeck

CFG = {"permutations_per_product": 4, "maximum_reveals": 14, "random_seed": 24}


def deck(key, day, prices):
    name = "review:" + key
    return SellerDeck(
        f"{name}@2026-12-{day}::reviewed-v2",
        name,
        None,
        name,
        tuple(SellerCard(str(i), str(i), str(i), p, "USD") for i, p in enumerate(prices)),
    )


def test_no_future_leak_and_price_scale():
    cost = Schedule(252, 0)
    a = ("A", 2000, 3, [2000, 1800, 1700])
    b = ("B", 200000, 3, [200000, 180000, 170000])
    counterfactual = ("other", 200, 3, [2000, 1800, 1])
    assert _state(a, 2, cost, True) == _state(counterfactual, 2, cost, True)
    assert _state(a, 2, cost, False) == _state(b, 2, cost, False)
    assert _state(a, 2, cost, True) != _state(b, 2, cost, True)
    decisions = _fit([a, b], cost, "usd", True)
    assert _apply(a, decisions, cost, True) == (1, False)
    assert _apply(b, decisions, cost, True) == (3, False)


def test_equal_product_weights_and_objective_specific_fit():
    a = ("A", 100, 3, [100, 100, 100])
    b = ("B", 10000, 3, [10000, 9500, 9500])
    cost = Schedule(100, 0)
    assert _cap([a] * 10 + [b], cost, "usd") == 2
    assert _cap([a] * 10 + [b], cost, "normalized") == 1
    assert _apply(b, {}, cost, True) == (1, True)


def test_parallel_round_charges_and_visibility():
    serial = Schedule(2, 3)
    batch = Schedule(2, 3, 2)
    assert serial.charge(3) == 15
    assert batch.charge(3) == 12
    assert batch.charge(2) == 7
    assert batch.gates(5) == [2, 4, 5]
    assert _apply(("a", 50, 3, [100, 99, 10]), {}, batch, True) == (2, True)
    with pytest.raises(ValueError):
        Schedule(float("nan"), 1)
    with pytest.raises(ValueError):
        Schedule(1, 1, False)


def test_disjoint_future_only():
    a = deck("a", 10, [100, 101, 102])
    with pytest.raises(ValueError, match="overlapping"):
        validate_split([a], [deck("a", 11, [100, 100, 100])])
    with pytest.raises(ValueError, match="later"):
        validate_split([a], [deck("b", 10, [100, 100, 100])])
    with pytest.raises(ValueError, match="duplicate"):
        validate_split([a, a], [deck("b", 11, [100, 100, 100])])


def test_refit_reproducible_on_synthetic_flat_decks():
    train = [deck("a", 10, [100, 100, 100]), deck("b", 10, [700, 700, 700])]
    test = [deck("c", 11, [100, 100, 100]), deck("d", 12, [700, 700, 700])]
    for target in ["normalized", "usd"]:
        args = (train, test, CFG, Schedule(10, 0), target)
        observed = compare_reviewed(*args, refits=50)
        assert observed == compare_reviewed(*args, refits=50)
        assert observed["fixed_depth"] == 1
        assert observed["pointwise_interval"] == [0, 0]
        assert observed["arms"]["scale_aware"]["calls"] == 1
        assert observed["arms"]["all"]["calls"] == 3
        assert observed["groups"] == 2


def test_final_reveal_proposition_by_enumeration():
    for outcomes in product(range(-3, 4), repeat=3):
        conditional = sum(max(0, x) for x in outcomes)
        prior = max(0, sum(outcomes))
        assert conditional - prior == min(conditional, sum(max(-x, 0) for x in outcomes))


def test_precision_simulation_requires_variation():
    inputs = dict(seed=10, replicates=400, half_width=0.25, sizes=[10, 500])
    with pytest.raises(ValueError):
        plan_precision([1, 1], **inputs)
    result = plan_precision([-1, 1], **inputs)
    assert result == plan_precision([-1, 1], **inputs)
    assert result[1]["within_target"] > result[0]["within_target"]


def test_original_serial_and_shared_merchant_deletions():
    from autonomous_shopping_optimizer.prospective import company_influence

    train = [deck(x, 10, [100] * 4) for x in "ab"]
    test = [deck(x, 11, [500] * 4) for x in "cd"]
    args = (train, test, CFG, Schedule(2, 0), "usd")
    old = compare_reviewed(*args, refits=40)["original_serial"]
    assert old["calls"] == 1
    assert old["loss"] == 5.02
    batched = compare_reviewed(train, test, CFG, Schedule(1, 0, 2), "usd", refits=40)
    assert batched["original_serial"] is None
    influence = company_influence(*args)
    assert len(influence) == 4
    assert all(v["scale_aware_minus_fixed"] == 0 for v in influence)
    test[0] = deck("c", 11, [100] * 3)
    result = company_influence(*args)
    assert result[0]["evaluation_groups"] == 1
    assert result[0]["scale_aware_minus_fixed"] is None
    assert result[-1]["evaluation_groups"] == 2


def test_serial_batched_pairing_keeps_price_variation_out_of_constant_difference():
    train = [deck("a", 10, [100] * 3), deck("b", 10, [500] * 3)]
    test = [deck("c", 11, [200] * 3), deck("d", 12, [10000] * 3)]
    primary = ("usd", Schedule(5, 2))
    secondary = {
        "parallel": ("usd", Schedule(5, 2, 2)),
        "parallel_normalized": ("normalized", Schedule(5, 2, 2)),
    }
    summaries, paired = compare_reviewed_design(train, test, CFG, primary, secondary, refits=48)
    assert summaries["primary"] == compare_reviewed(train, test, CFG, primary[1], "usd", refits=48)
    assert list(paired) == ["parallel"]
    # One extra call, same cost for the first round. Paired resampling
    # cancels large price differences between the two held-out products.
    assert paired["parallel"]["difference"] == pytest.approx(0.05)
    assert paired["parallel"]["pointwise_interval"] == pytest.approx([0.05, 0.05])
