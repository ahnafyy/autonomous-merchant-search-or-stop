"""Private EUR development replay. No network, raw exports or confirmatory scoring."""

import csv
import json
import random
import sys
from collections import Counter, defaultdict
from itertools import accumulate, combinations, permutations
from pathlib import Path
from statistics import fmean, quantiles

from autonomous_shopping_optimizer.prospective import Schedule, _apply, _cap, _fit

from scripts.audit_personal_care import LOREAL, SOURCES, audit, screen

FEES = (0, 1, 5, 10, 25, 50, 100, 200, 500)
ORDERS = tuple(permutations(range(3)))
SUBSETS = tuple(s for k in (1, 2, 3) for s in combinations(range(3), k))


def load_panel(root, research):
    plan = json.loads((research / "croatian-webshop-read-07.json").read_text())
    expected = json.loads((research / "croatian-webshop-feasibility-07.json").read_text())
    if audit(root, plan) != expected:
        raise ValueError("published audit mismatch")
    sources = []
    for name in SOURCES:
        with (root / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
            sources.append(screen(csv.DictReader(f, delimiter=";", strict=True))[0])
    panel = {}
    for code in sorted(set.intersection(*(set(s) for s in sources))):
        rows = [s[code] for s in sources]
        if rows[0][3] is None or len({(row[0], row[3]) for row in rows}) != 1:
            continue
        panel[code] = rows[0][0], tuple(int(row[1] * 100) for row in rows)
    if len(panel) != expected["intersection"]["matched_ml"]:
        raise ValueError("unexpected matched count")
    return panel


def tie_check(panel):
    out = {}
    for a, b, c in ORDERS:
        if a > b:
            continue
        gaps = [p[a] - p[c] for _, p in panel.values() if p[a] == p[b]]
        if gaps:
            out[SOURCES[a] + "+" + SOURCES[b]] = {
                "ties": len(gaps),
                "third_lower": sum(x > 0 for x in gaps),
                "third_higher": sum(x < 0 for x in gaps),
                "third_equal": gaps.count(0),
                "mean_gross_gain_cents": round(fmean(max(0, x) for x in gaps), 6),
            }
    return out


def paths(panel, normalized, orders=ORDERS):
    for key, (_, p) in panel.items():
        for order in orders:
            # A constant denominator makes the existing normalized loss absolute EUR.
            yield (
                key,
                sorted(p)[1] if normalized else 100,
                3,
                tuple(accumulate((p[i] for i in order), min)),
            )


def choose_subset(train, fee):
    def total(subset):
        return sum(min(p[i] for i in subset) for _, p in train.values()) + (
            len(train) * len(subset) * fee
        )

    return min(SUBSETS, key=total)


def rank_sellers(train):
    """Greedy order: minimize training prefix cost at each additional reveal."""
    remaining = set(range(3))
    order = []
    while remaining:

        def total(j, prefix=tuple(order)):
            return sum(min(p[i] for i in (*prefix, j)) for _, p in train.values())

        chosen = min(remaining, key=lambda j: (total(j), j))
        order.append(chosen)
        remaining.remove(chosen)
    return tuple(order)


def replay(panel, fee, *, parent=False):
    """One test fold per brand or corporate family. All six orders stay together."""
    schedule = Schedule(fee, 0)
    groups = {k: ("loreal" if parent and b in LOREAL else b) for k, (b, _) in panel.items()}
    if len(set(groups.values())) < 2:
        raise ValueError("need at least two groups")
    totals = defaultdict(Counter)
    folds = {}
    for group in sorted(set(groups.values())):
        train = {k: v for k, v in panel.items() if groups[k] != group}
        test = {k: v for k, v in panel.items() if groups[k] == group}
        train_paths = list(paths(train, False))
        fixed = _cap(train_paths, schedule, "normalized")
        aware = _fit(train_paths, schedule, "normalized", True)
        ratio = _fit(train_paths, schedule, "normalized", False)
        scaled = _fit(list(paths(train, True)), schedule, "normalized", True)
        subset = choose_subset(train, fee)
        order = rank_sellers(train)
        ordered = list(paths(train, False, (order,)))
        ordered_model = _fit(ordered, schedule, "normalized", True)
        ordered_cap = _cap(ordered, schedule, "normalized")
        ranked_diffs = []
        for row in paths(test, False, (order,)):
            depth, miss = _apply(row, ordered_model, schedule, True)
            ranked_diffs.append(
                row[3][depth - 1] - row[3][ordered_cap - 1] + (depth - ordered_cap) * fee
            )
            for name, k, missing in [
                ("ranked_adaptive", depth, miss),
                ("ranked_fixed", ordered_cap, False),
                ("ranked_two", 2, False),
                ("ranked_first", 1, False),
            ]:
                totals[name].update(cents=row[3][k - 1] + k * fee, calls=k, unseen=int(missing))
        diffs = []
        for row in paths(test, False):
            key, _, _, prefix = row
            prices = test[key][1]
            calls, unseen = _apply(row, aware, schedule, True)
            diffs.append(prefix[calls - 1] - prefix[1] + fee * (calls - 2))
            for name, (depth, miss) in {
                "first": (1, False),
                "two": (2, False),
                "all": (3, False),
                "fixed": (fixed, False),
                "adaptive": (calls, unseen),
                "ratio": _apply(row, ratio, schedule, False),
                "normalized_adaptive": _apply(row, scaled, schedule, True),
                "seller_subset": (len(subset), False),
            }.items():
                best = (
                    min(prices[i] for i in subset) if name == "seller_subset" else prefix[depth - 1]
                )
                totals[name].update(cents=best + depth * fee, calls=depth, unseen=int(miss))
        folds[group] = dict(
            products=len(test),
            cap=fixed,
            ranked_cap=ordered_cap,
            order=[SOURCES[i] for i in order],
            ranked_adaptive_minus_fixed_cents=round(fmean(ranked_diffs), 6),
            subset=[SOURCES[i] for i in subset],
            adaptive_minus_two_cents=round(fmean(diffs), 6),
        )
    n = len(panel) * len(ORDERS)
    return {
        "folds": folds,
        "means": {
            arm: {
                k: round(v / (len(panel) if arm.startswith("ranked_") else n), 6)
                for k, v in metrics.items()
            }
            for arm, metrics in totals.items()
        },
    }


def ranked_gains(panel, fee):
    """Paired cents saved vs a fitted fixed cap, in the same learned order."""
    schedule = Schedule(fee, 0)
    gains = []
    for group in sorted({b for b, _ in panel.values()}):
        train = {k: v for k, v in panel.items() if v[0] != group}
        test = {k: v for k, v in panel.items() if v[0] == group}
        orders = (rank_sellers(train),)
        fit = list(paths(train, False, orders))
        model = _fit(fit, schedule, "normalized", True)
        cap = _cap(fit, schedule, "normalized")
        for row in paths(test, False, orders):
            k, _ = _apply(row, model, schedule, True)
            gains.append(row[3][cap - 1] - row[3][k - 1] + (cap - k) * fee)
    return gains


def refit(panel, fee, draws=1000):
    """Condition on brands and stores. Each product draw keeps all three prices."""
    blocks = defaultdict(list)
    for item in panel.values():
        blocks[item[0]].append(item)
    randomizer = random.Random(20261230)
    gains = ranked_gains(panel, fee)
    samples = []
    for _ in range(draws):
        sampled = [
            v for b in sorted(blocks) for v in randomizer.choices(blocks[b], k=len(blocks[b]))
        ]
        samples.append(fmean(ranked_gains(dict(enumerate(sampled)), fee)))
    limits = quantiles(samples, n=40, method="inclusive")
    return {
        "draws": draws,
        "mean_gain_cents": round(fmean(gains), 6),
        "products_lower_cost": sum(g > 0 for g in gains),
        "products_higher_cost": sum(g < 0 for g in gains),
        "products_equal_cost": gains.count(0),
        "percentiles_2_5_and_97_5_cents": [round(limits[i], 6) for i in (0, -1)],
    }


def report(panel):
    # Under uniform order, E[min of two] = (2*lowest + middle)/3.
    gaps = [sorted(p)[1] - min(p) for _, p in panel.values()]
    return {
        "scope": "Exploratory Croatian EUR posted prices, 2026-12-30 only",
        "products": len(panel),
        "orders_per_product": len(ORDERS),
        "third_strictly_better_orders": 2 * sum(g > 0 for g in gaps),
        "third_break_even_cents": round(fmean(gaps) / 3, 6),
        "ties": tie_check(panel),
        "ranked_fixed_minus_adaptive": {fee: refit(panel, fee) for fee in (5, 10, 25)},
        "by_brand": {fee: replay(panel, fee) for fee in FEES},
        "by_family": {fee: replay(panel, fee, parent=True) for fee in FEES},
    }


if __name__ == "__main__":
    print(
        json.dumps(
            report(load_panel(Path(sys.argv[1]), Path("research"))), sort_keys=True, indent=2
        )
    )
