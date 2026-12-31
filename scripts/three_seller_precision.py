"""Design sensitivity using only the archived December 30 development trio."""

import json
import random
import sys
from collections import defaultdict
from math import ceil
from pathlib import Path
from statistics import fmean, quantiles, stdev

from autonomous_shopping_optimizer.prospective import Schedule, _apply, _cap, _fit

from scripts.explore_three_sellers import FEES, LOREAL, load_panel, paths, rank_sellers

SELECTED = (5, 10, 25)


def paired(panel, fees, *, family=False):
    """Savings in euro cents per product. Positive favors ranking or adaptation."""
    groups = {k: "loreal" if family and b in LOREAL else b for k, (b, _) in panel.items()}
    if len(set(groups.values())) < 2:
        raise ValueError("need multiple training and test groups")
    out = defaultdict(list)
    for group in sorted(set(groups.values())):
        train = {k: v for k, v in panel.items() if groups[k] != group}
        test = {k: v for k, v in panel.items() if groups[k] == group}
        order = (rank_sellers(train),)
        fit = list(paths(train, False, order))
        held = list(paths(test, False, order))
        for key, _, _, prefix in held:
            lo, mid, hi = sorted(test[key][1])
            out["order_one"].append((lo + mid + hi) / 3 - prefix[0])
            out["order_two"].append((2 * lo + mid) / 3 - prefix[1])
        random_fit = list(paths(train, False))
        random_held = list(paths(test, False))
        for fee in fees:
            schedule = Schedule(fee, 0)
            # Match the prospective contrast, integrating out random order.
            fixed = _cap(random_fit, schedule, "normalized")
            aware = _fit(random_fit, schedule, "normalized", True)
            product = defaultdict(list)
            for row in random_held:
                depth, _ = _apply(row, aware, schedule, True)
                prefix = row[3]
                product[row[0]].append(
                    prefix[fixed - 1] - prefix[depth - 1] + (fixed - depth) * fee
                )
            out[f"uniform_cap_{fee}"].extend(map(fmean, product.values()))
            cap = _cap(fit, schedule, "normalized")
            model = _fit(fit, schedule, "normalized", True)
            for row in held:
                k, _ = _apply(row, model, schedule, True)
                p = row[3]
                adaptive = p[k - 1] + k * fee
                out[f"stop_cap_{fee}"].append(p[cap - 1] + cap * fee - adaptive)
                out[f"stop_one_{fee}"].append(p[0] + fee - adaptive)
    for fee in fees:
        out[f"joint_{fee}"] = [
            a + b for a, b in zip(out["order_one"], out[f"stop_one_{fee}"], strict=True)
        ]
    return out


def product_counts(sd, target, shared_sd):
    """Nominal normal half-width with a non-shrinking shared shock in cents."""
    if sd < 0 or target <= 0 or shared_sd < 0:
        raise ValueError("invalid sensitivity inputs")
    budget = (target / 1.96) ** 2 - shared_sd**2
    if budget <= 0:
        return None
    return max(1, ceil(sd**2 / budget))


def report(panel, draws=1000):
    blocks = defaultdict(list)
    for item in panel.values():
        blocks[item[0]].append(item)
    rng = random.Random(20261230)
    samples = defaultdict(list)
    for _ in range(draws):
        sample = [v for b in sorted(blocks) for v in rng.choices(blocks[b], k=len(blocks[b]))]
        for name, gains in paired(dict(enumerate(sample)), SELECTED).items():
            samples[name].append(fmean(gains))
    estimates = paired(panel, FEES)
    families = paired(panel, FEES, family=True)
    contrasts = {}
    for name, gains in estimates.items():
        sd = stdev(gains)
        entry = {
            "paired_mean": round(fmean(gains), 6),
            "family_holdout_mean": round(fmean(families[name]), 6),
            "paired_sd": round(sd, 6),
        }
        if name in samples:
            limits = quantiles(samples[name], n=40, method="inclusive")
            entry.update(
                refit_percentiles=[round(limits[i], 6) for i in (0, -1)],
                refit_sd=round(stdev(samples[name]), 6),
                sensitivity=[
                    dict(half_width=h, shared_sd=s, products=product_counts(sd, h, s))
                    for h in (1, 2, 5)
                    for s in (0, 0.5, 1)
                ],
            )
        contrasts[name] = entry
    return {
        "scope": "Development only. Euro cents. One date and three stores. No lock.",
        "products": len(panel),
        "draws": draws,
        "seed": 20261230,
        "contrasts": contrasts,
    }


if __name__ == "__main__":
    print(
        json.dumps(
            report(load_panel(Path(sys.argv[1]), Path("research"))), indent=2, sort_keys=True
        )
    )
