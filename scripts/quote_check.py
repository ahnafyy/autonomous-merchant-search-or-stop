"""Offline exploratory replication. Python 3.11+, standard library only."""

import json
from itertools import permutations
from pathlib import Path
from statistics import fmean


def predict(history, tied, fee):
    """Completed training orders as (first pair tied, realized gain in cents)."""
    pool = [g for _, g in history]
    local = [g for t, g in history if t == tied] or pool
    if not pool:
        raise ValueError("no training products")
    probability = (fmean(g > 0 for g in pool) + fmean(g > 0 for g in local)) / 2
    expected = (fmean(pool) + fmean(local)) / 2
    return {
        "probability": probability,
        "conditional": expected / probability if probability else None,
        "expected": expected,
        "search": expected > fee,
    }


def score(blocks, fee):
    base, revised, gains, forecasts, net, fixed, calls = [], [], [], [], [], [], []
    for i, target in enumerate(blocks):
        train = [row for j, block in enumerate(blocks) if i != j for row in block]
        p = fmean(g > 0 for _, g in train)
        cap = fmean(g for _, g in train) > fee
        by_state = {t: predict(train, t, fee) for t in {row[0] for row in target}}
        for tied, g in target:
            d = by_state[tied]
            base.append((p - (g > 0)) ** 2)
            revised.append((d["probability"] - (g > 0)) ** 2)
            gains.append(g)
            forecasts.append(d["expected"])
            calls.append(d["search"])
            net.append((g - fee) * d["search"])
            fixed.append((g - fee) * cap)
    return dict(
        products=len(blocks), base_brier=fmean(base), revised_brier=fmean(revised),
        observed=fmean(gains), predicted=fmean(forecasts), calls=sum(calls),
        vs_two=fmean(net), vs_three=fmean(net) - fmean(gains) + fee,
        vs_cap=fmean(net) - fmean(fixed),
    )


def replay(data):
    # Ranks encode equality only. Each unique minimum wins in two orders.
    # For the *linear* mean prediction, replace each winning gap by its
    # state mean. Within each winning type all coefficients are identical.
    # Do not infer individual actions or tail risk from these replacements.
    fee = data["fee"]
    if data["training_lower_bound"] / 2 <= fee:
        raise ValueError("aggregate reconstruction cannot certify actions")
    # For each sorted triple type, count the six labeled permutations.
    types = {}
    for pattern in data["counts"]:
        pairs = list(permutations(pattern))
        types[pattern] = [
            (sum((a == b) == t for a, b, c in pairs),
             sum((a == b) == t and c < min(a, b) for a, b, c in pairs))
            for t in (False, True)
        ]
    weights = data["counts"]
    n = sum(weights.values())
    totals = [
        [sum(weights[k] * types[k][s][j] for k in weights) for j in range(2)]
        for s in range(2)
    ]
    sizes = [data["mean_win"][key] for key in ("different", "tie")]
    base = revised = predicted = 0
    for k, count in weights.items():
        train = [(m - a, w - b) for (m, w), (a, b) in zip(totals, types[k], strict=True)]
        p = sum(w for m, w in train) / (6 * (n - 1))
        g = sum(w * sizes[i] for i, (m, w) in enumerate(train)) / (6 * (n - 1))
        for i, (m, wins) in enumerate(types[k]):
            total, good = train[i]
            q = (p + good / total) / 2 if total else p
            value = (g + sizes[i] * good / total) / 2 if total else g
            base += count * (wins * (1 - p) ** 2 + (m - wins) * p**2)
            revised += count * (wins * (1 - q) ** 2 + (m - wins) * q**2)
            predicted += count * m * value
    observed = sum(w * sizes[i] for i, (_, w) in enumerate(totals)) / (6 * n)
    result = dict(
        products=n, base_brier=base / (6 * n), revised_brier=revised / (6 * n),
        observed=observed, predicted=predicted / (6 * n), calls=6 * n,
        vs_two=observed - fee, vs_three=0.0, vs_cap=0.0,
    )
    return {k: round(v, 6) for k, v in result.items()}


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("quote_counts.json").read_text())
    print(json.dumps(replay(data), indent=2))
