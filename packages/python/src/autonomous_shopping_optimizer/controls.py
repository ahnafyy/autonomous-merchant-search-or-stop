"""Exploratory paired controls on the existing UCP split. No tuning on test SKUs."""

from __future__ import annotations

import random
from collections import defaultdict
from statistics import fmean

from autonomous_shopping_optimizer.replay import seller_order


def paths(decks, config):
    for deck in decks:
        prices = {card.seller_id: card.price_minor for card in deck.cards}
        limit = min(len(prices), config["maximum_reveals"])
        median = float(deck.median_price_minor)
        for rep in range(config["permutations_per_product"]):
            order = seller_order(deck, seed=config["random_seed"], replicate=rep)
            best = prices[order[0]]
            prefix = []
            for seller in order[:limit]:
                best = min(best, prices[seller])
                prefix.append(best)
            yield deck.product_id, median, len(prices), prefix


def threshold_depth(prefix, bp):
    return next((i for i, p in enumerate(prefix, 1) if p * 10000 <= bp * prefix[0]),
                len(prefix))


def tune(calibration, config, cost):
    depths = range(1, config["maximum_reveals"] + 1)
    thresholds = sorted(config["threshold_basis_points"], reverse=True)
    sums = defaultdict(lambda: [0.0] * (len(depths) + len(thresholds)))
    counts = defaultdict(int)
    for sku, median, _, prefix in paths(calibration, config):
        counts[sku] += 1
        losses = [(p + cost * k) / median for k, p in enumerate(prefix, 1)]
        totals = sums[sku]
        for k in depths:
            totals[k - 1] += losses[min(k, len(prefix)) - 1]
        for j, bp in enumerate(thresholds, len(depths)):
            totals[j] += losses[threshold_depth(prefix, bp) - 1]
    scores = [fmean(row[j] / counts[s] for s, row in sums.items())
              for j in range(len(depths) + len(thresholds))]
    return (min(depths, key=lambda k: scores[k - 1]),
            min(thresholds, key=lambda bp: scores[len(depths) + thresholds.index(bp)]))


def adaptive_depth(prefix, size, policy):
    width = policy.relative_price_bin_basis_points
    for k, price in enumerate(prefix, 1):
        bucket = price * 10000 // prefix[0] // width * width
        if (k, size - k, len(prefix) - k, bucket) not in policy.continue_states:
            return k
    return len(prefix)


def compare(calibration, held_out, config, cost_minor, policy, seed):
    """Compute equal-SKU means and reuse the same bootstrap draws across controls."""
    if {d.product_id for d in calibration} & {d.product_id for d in held_out}:
        raise ValueError("overlapping SKUs")
    cost = float(cost_minor)
    k, bp = tune(calibration, config, cost)
    arms = ("adaptive", "search_all", "first", "fixed", "threshold", "random", "oracle")
    sums = defaultdict(lambda: [[0.0] * 3 for _ in arms])
    counts = defaultdict(int)
    rng = random.Random(f"depth:{seed}")
    for sku, median, size, prefix in paths(held_out, config):
        counts[sku] += 1
        n = len(prefix)
        depths = (adaptive_depth(prefix, size, policy), n, 1, min(k, n),
                  threshold_depth(prefix, bp), rng.randint(1, n),
                  min(range(1, n + 1), key=lambda j: prefix[j - 1] + cost * j))
        for totals, j in zip(sums[sku], depths, strict=True):
            total = prefix[j - 1] + cost * j
            totals[0] += total / median
            totals[1] += total / 100
            totals[2] += j
    ids = sorted(sums)
    rows = [[[v / counts[s] for v in arm] for arm in sums[s]] for s in ids]
    metrics = ("normalized", "usd", "reveals")
    means = {name: {m: fmean(row[i][j] for row in rows) for j, m in enumerate(metrics)}
             for i, name in enumerate(arms)}
    rng = random.Random(seed)
    reps = config["bootstrap_replicates"]
    boot = {name: [] for name in arms[1:]}
    dollars = {name: [] for name in arms[1:]}
    for _ in range(reps):
        sample = [rows[rng.randrange(len(rows))] for _ in rows]
        for i, name in enumerate(arms[1:], 1):
            boot[name].append(fmean(row[0][0] - row[i][0] for row in sample))
            dollars[name].append(fmean(row[0][1] - row[i][1] for row in sample))
    for name, draws in boot.items():
        usd = sorted(dollars[name])
        means[name]["usd_ci"] = [usd[int(0.025 * reps)], usd[int(0.975 * reps)]]
        draws.sort()
        means[name]["delta"] = means["adaptive"]["normalized"] - means[name]["normalized"]
        means[name]["ci"] = [draws[int(0.025 * reps)], draws[int(0.975 * reps)]]
    return {"fixed_k": k, "threshold_bp": bp, "clusters": len(ids), "arms": means}
