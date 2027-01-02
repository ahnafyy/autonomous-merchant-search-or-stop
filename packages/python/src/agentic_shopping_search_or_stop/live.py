"""One-step decisions from comparable, previously completed quote sequences."""

from math import isfinite


def _prices(values):
    if (
        not isinstance(values, (list, tuple))
        or not values
        or any(type(x) is not int or not 0 < x <= 9007199254740991 for x in values)
    ):
        raise ValueError("use nonempty sequences of positive safe integer minor units")


def _signal(values, n):
    if n == 1:
        return "first"
    prior = min(values[: n - 1])
    return "lower" if values[n - 1] < prior else "tie" if values[n - 1] == prior else "higher"


def live_decision(*, quotes, history, cost_minor, can_inspect, min_samples=1):
    """Estimate the next quote conditional on depth and last move. No I/O.

    history contains comparable full sequences excluding this episode.
    cost_minor includes incremental visible delay and all avoidable charges.
    The host checks remaining sellers, availability and budgets before every call.
    """
    _prices(quotes)
    if (
        type(can_inspect) is not bool
        or type(min_samples) is not int
        or not 1 <= min_samples <= 9007199254740991
    ):
        raise ValueError("invalid permit or minimum support")
    if (
        type(cost_minor) not in (int, float)
        or not 0 <= cost_minor <= 9007199254740991
        or not isfinite(cost_minor)
    ):
        raise ValueError("invalid incremental cost")
    if not isinstance(history, (list, tuple)):
        raise ValueError("expected historical paths")
    n = len(quotes)
    best = min(quotes)
    signal = _signal(quotes, n)
    count = wins = 0
    mean = m2 = total = largest = 0.0
    for path in history:
        _prices(path)
        if len(path) <= n or _signal(path, n) != signal:
            continue
        price = quotes[0] * (path[n] / path[0])
        count += 1
        delta = price - mean
        mean += delta / count
        m2 += delta * (price - mean)
        # Compare integer products so an exact tie cannot round into a discount.
        gain = max(0, best * path[0] - quotes[0] * path[n]) / path[0]
        wins += gain > 0
        total += gain
        largest = max(largest, gain)
    value = total / count if count else None
    net = value - cost_minor if count else None
    action = "STOP"
    if can_inspect:
        if count < min_samples:
            action = "ABSTAIN"
        elif net > 1e-12 * max(1.0, best, cost_minor):
            action = "SEARCH"
    return dict(
        action=action,
        signal=signal,
        samples=count,
        improvements=wins,
        best_minor=best,
        probability=wins / count if count else None,
        conditional_saving_minor=total / wins if wins else None,
        variance_minor2=max(0.0, m2 / count) if count else None,
        expected_saving_minor=value,
        net_minor=net,
        incremental_cost_minor=cost_minor,
        net_without_largest_minor=(total - largest) / (count - 1) - cost_minor
        if count > 1
        else None,
    )
