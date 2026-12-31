"""Exploratory, product-held-out probability and economic baselines."""

import json
from statistics import fmean

from scripts.live_replay import observations
from scripts.model_cost_replay import evaluate, group, interval
from scripts.verify_us_groups import ROOT, historical


def audit(panel, fee):
    groups = group(observations(panel))
    rates = [fmean(g > 0 for _, g in paths) for paths in groups]
    if len(groups) < 2:
        raise ValueError("need at least two products")
    live_scores, base_scores = [], []
    for i, paths in enumerate(groups):
        # No prices or outcomes of the target product inform this baseline.
        base = fmean(rate for j, rate in enumerate(rates) if j != i)
        live_scores.append(fmean((d["probability"] - (g > 0)) ** 2 for d, g in paths))
        base_scores.append(fmean((base - (g > 0)) ** 2 for _, g in paths))
    paired = [a - b for a, b in zip(live_scores, base_scores, strict=True)]
    costs = evaluate(groups, fee)
    cap_diff = [row[2] for row in costs]
    result = {
        "scope": "exploratory historical reference-screened products; no new offers",
        "products": len(groups),
        "paths": sum(map(len, groups)),
        "observed_win_rate": fmean(rates),
        "live_brier": fmean(live_scores),
        "unconditional_brier": fmean(base_scores),
        "live_minus_unconditional_brier": fmean(paired),
        "brier_difference_conditional_product_bootstrap": interval(paired),
        "predicted_gross_cents": fmean(
            fmean(d["expected_saving_minor"] for d, _ in paths) for paths in groups
        ),
        "observed_gross_cents": fmean(fmean(g for _, g in paths) for paths in groups),
        "fee_cents": fee,
        "calibrated_cap_three_share": fmean(row[4] for row in costs),
        "live_minus_calibrated_cap_net_benefit_cents": fmean(cap_diff),
        "cap_difference_conditional_product_bootstrap_cents": interval(cap_diff),
    }
    return {
        k: round(v, 6) if isinstance(v, float) else [round(x, 6) for x in v]
        if isinstance(v, tuple) else v
        for k, v in result.items()
    }


def run():
    panel = historical()["ucp_reference_checked"]
    if len(panel) != 30:
        raise ValueError("historical reference-screened cohort changed")
    fee = json.loads((ROOT / "research/live-replay.json").read_bytes())["fees"]["paid2"]["cost"]
    return audit(panel, fee)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
