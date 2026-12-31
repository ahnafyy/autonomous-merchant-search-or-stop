import pytest
from agentic_shopping_search_or_stop import live_decision


def decide(quotes=(10000, 10000), cost=10, **kw):
    return live_decision(
        quotes=quotes,
        history=[[10000, 10000, 7000]] + [[10000, 10000, 10000]] * 99 + [[10000, 9000, 9200]],
        cost_minor=cost,
        can_inspect=kw.get("allowed", True),
        min_samples=kw.get("support", 1),
    )


def test_rare_gain_and_debug():
    d = decide()
    assert d["probability"] == 0.01 and d["expected_saving_minor"] == 30
    assert d["action"] == "SEARCH" and d["net_minor"] == 20\n    assert d["incremental_cost_minor"] == 10
    assert d["net_without_largest_minor"] == -10
    assert d["variance_minor2"] == pytest.approx(89100)
    assert decide(cost=30)["action"] == "STOP"
    assert decide(allowed=False)["action"] == "STOP"


def test_reveal_and_rescale():
    assert decide((5000, 5000))["expected_saving_minor"] == 15
    assert decide((10000, 9000))["action"] == "STOP"
    assert decide((10000, 9000), support=2)["action"] == "ABSTAIN"
    assert decide((10000, 11000))["probability"] is None
    assert decide((10000, 11000), allowed=False)["action"] == "STOP"


@pytest.mark.parametrize("q", [[], [True], [0], [100, -1], [1.1]])
def test_bad_prices(q):
    with pytest.raises(ValueError):
        decide(q)


def test_equal_variance_different_actions():
    def run(a, b):
        return live_decision(
            quotes=[100], history=[[100, a], [100, b]], cost_minor=1, can_inspect=True
        )

    x, y = run(80, 100), run(100, 120)
    assert x["variance_minor2"] == y["variance_minor2"] == 100
    assert (x["action"], y["action"]) == ("SEARCH", "STOP")


@pytest.mark.parametrize("scale", [1, 10**9])
def test_scaled_tie(scale):
    a, b = 1029 * scale, 963 * scale
    d = live_decision(quotes=[a, b], history=[[a, b, b]], cost_minor=0, can_inspect=True)
    assert d["probability"] == 0 and d["expected_saving_minor"] == 0
