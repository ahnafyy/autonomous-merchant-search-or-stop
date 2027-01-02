from statistics import fmean

import pytest

from scripts.verify_us_groups import evaluate, select, trajectories


def test_only_matching_subset():
    ts = {("abc", m): "Pencil 12 pack" for m in "bcd"}
    ts["abc", "a"] = "Pencil 24 pack"
    assert select("abc", "dcba", ts) == ("b", "c", "d")
    assert not select("abc", "abc", ts)


def test_exact_order_value_and_weight():
    a = {"one": [(100, 200, 300)], "two": [(200, 200, 200)] * 3}
    rows = list(trajectories(a))
    assert len(rows) == 24
    assert fmean(p[1] - p[-1] for k, _, _, p in rows if k == "one") == pytest.approx(100 / 3)
    result = evaluate(a, {"base": {"incremental_cents": [1] * 14}})
    s = result["scenarios"]["base"]
    assert s["two_minus_all"] == pytest.approx(100 / 6 - 1)
    assert s["two_minus_all_without_largest"] == -1
    assert s["all_wins"] == 1


def test_no_single_product_fit():
    with pytest.raises(ValueError):
        evaluate({"one": [(100, 100, 100)]}, {})


def test_three_then_four_equal_day_weights():
    a = {"one": [(100, 200, 300), (100, 100, 100, 100)], "two": [(100, 100, 100)]}
    r = evaluate(a, {"test": {"incremental_cents": [1] * 14}})
    assert r["paths"] == 36
    assert r["scenarios"]["test"]["gross_after_two"] == pytest.approx(100 / 12)
