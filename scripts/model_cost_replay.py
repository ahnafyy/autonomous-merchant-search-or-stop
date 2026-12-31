"""Uncached API price and exposed-time sensitivity on historical UCP products.

This is a cost-only replay, not a benchmark of model accuracy, duration or usage.
"""
import csv
import random
import sys
from collections import defaultdict
from functools import lru_cache
from itertools import chain, product
from statistics import fmean

from scripts.live_replay import observations
from scripts.us_wait_replay import compute
from scripts.verify_us_groups import historical

# USD per million input and billed output tokens; standard short context.
# See docs/model-pricing-sensitivity.md for dated provider citations.
RATES = {
    "gpt-6.3-astra": (8, 40),
    "gpt-6.2-sol": (2, 10),
    "claude-opus-5-6": (4, 20),
    "claude-fable-5-2": (8, 40),
}
WORKLOADS = {
    "compact": (116, 17),
    "structured": (2000, 250),
    "agentic": (8000, 1500),
    "heavy": (50000, 10000),
}
HOURS = (0, 25.81, 50, 100, 300)
SECONDS = (2, 8, 32)
TOOL_USD = (0, 0.005)
SEED = 20261231
DRAWS = 2000


def cost(rates, tokens, hour, seconds, tool):
    """Constant per-call workload. All output includes any billed reasoning."""
    model = sum(a * b for a, b in zip(rates, tokens, strict=True)) / 1e6
    # Model compute is already included in the API rate.
    app = compute(seconds)
    wait = seconds * hour / 3600
    return dict(model=100 * model, tool=100 * tool, app=100 * app, wait=100 * wait)


def group(rows):
    out = defaultdict(list)
    for k, decision, gain in rows:
        out[k].append((decision, gain))
    return [out[k] for k in sorted(out)]


def evaluate(groups, fee):
    """Equal product weights. Cap selected solely on other products."""
    gross = [fmean(g for _, g in paths) for paths in groups]
    total = sum(gross)
    results = []
    for paths, value in zip(groups, gross, strict=True):
        # If stopping after two is tied with the 3-cap in calibration, stop.
        fixed_search = (total - value) / (len(gross) - 1) > fee
        search = [
            d["expected_saving_minor"] - fee > 1e-12 * max(1, d["best_minor"], fee)
            for d, _ in paths
        ]
        live = fmean((g - fee) * go for (_, g), go in zip(paths, search, strict=True))
        all_net = value - fee
        results.append(
            (
                live,
                live - all_net,
                live - (all_net if fixed_search else 0),
                fmean(search),
                float(fixed_search),
                all_net,
            )
        )
    return results


def interval(values):
    """Pointwise paired product bootstrap conditional on cross-fitted policies."""
    rng = random.Random(SEED)
    means = sorted(fmean(rng.choices(values, k=len(values))) for _ in range(DRAWS))
    return means[50], means[1950]


def analyze(panel):
    full = group(observations(panel))
    delete = [
        group(observations({k: v for k, v in panel.items() if k != omit}))
        for omit in sorted(panel)
    ]

    @lru_cache(maxsize=None)
    def replay(fee):
        values = evaluate(full, fee)
        live, all_diff, fixed_diff, searches, cap3, all_net = zip(*values, strict=True)
        bounds = interval(fixed_diff)
        deletes = [tuple(map(fmean, zip(*evaluate(g, fee), strict=True))) for g in delete]
        return dict(
            search_share=fmean(searches),
            calibrated_cap3_share=fmean(cap3),
            live_vs_two=fmean(live),
            live_vs_all=fmean(all_diff),
            live_vs_calibrated_cap=fmean(fixed_diff),
            cap_ci_low=bounds[0],
            cap_ci_high=bounds[1],
            cap_delete_min=min(d[2] for d in deletes),
            cap_delete_max=max(d[2] for d in deletes),
            all_delete_min=min(d[1] for d in deletes),
            all_delete_max=max(d[1] for d in deletes),
            all_vs_two=fmean(all_net),
            all_vs_two_without_largest=(sum(all_net) - max(all_net)) / (len(all_net) - 1),
        )

    def row(model, workload, rates, tokens, hour, seconds, tool):
        costs = cost(rates, tokens, hour, seconds, tool)
        fee = sum(costs.values())
        result = replay(fee)
        # Relative to three serial calls, an equal-duration parallel launch saves
        # two call durations. All three resource charges are still incurred.
        parallel = result["live_vs_all"] - 2 * costs["wait"]
        return {
            "model": model,
            "workload": workload,
            "input_tokens": tokens[0],
            "output_tokens": tokens[1],
            "usd_per_hour": hour,
            "seconds_per_call": seconds,
            **{key + "_cents": val for key, val in costs.items()},
            "total_cents": fee,
            **result,
            "live_vs_parallel_all": parallel,
        }

    for model, workload, hour, seconds, tool in product(
        RATES, WORKLOADS, HOURS, SECONDS, TOOL_USD
    ):
        yield row(model, workload, RATES[model], WORKLOADS[workload], hour, seconds, tool)
    for hour in HOURS:
        yield row("no-model", "direct", (0, 0), (0, 0), hour, 0.4, 0)


def write_report(panel, stream):
    rows = iter(analyze(panel))
    first = next(rows)
    writer = csv.DictWriter(stream, fieldnames=list(first), lineterminator="\n")
    writer.writeheader()
    for row in chain((first,), rows):
        writer.writerow({k: round(v, 8) if isinstance(v, float) else v for k, v in row.items()})


if __name__ == "__main__":
    panel = historical()["ucp_reference_checked"]
    if len(panel) != 30:
        raise ValueError("historical reference-checked cohort changed")
    # Do not include keys, merchant names or quotes in the output.
    write_report(panel, sys.stdout)
