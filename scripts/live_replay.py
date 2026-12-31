"""Leave out the entire target product, including every date and seller order."""

import json
from itertools import permutations
from statistics import fmean

from agentic_shopping_search_or_stop import live_decision

from scripts.verify_us_groups import ROOT, historical


def observations(panel):
    # One day per product avoids assigning greater weight to repeated observations.
    groups = {k: list(permutations(days[0])) for k, days in sorted(panel.items())}
    if not all(len(p) == 3 for v in groups.values() for p in v):
        raise ValueError("need exactly three sellers")
    rows = []
    for k, paths in groups.items():
        history = [p for other, v in groups.items() if k != other for p in v]
        for a, b, c in paths:
            d = live_decision(quotes=[a, b], history=history, cost_minor=0, can_inspect=True)
            rows.append((k, d, max(0, min(a, b) - c)))
    if any(d["action"] == "ABSTAIN" for _, d, _ in rows):
        raise ValueError("unsupported state")
    return rows


def summarize(rows, fees):
    out = {"products": len({k for k, _, _ in rows}), "paths": len(rows), "signals": {}, "fees": {}}
    for s in ("tie", "lower", "higher"):
        r = [(d, g) for _, d, g in rows if d["signal"] == s]
        if not r:
            continue
        out["signals"][s] = dict(
            n=len(r),
            mean_predicted=fmean(d["probability"] for d, g in r),
            observed=fmean(g > 0 for d, g in r),
            mean_gain=fmean(g for d, g in r),
            predicted_gain=fmean(d["expected_saving_minor"] for d, g in r),
        )
    out["brier"] = fmean((d["probability"] - int(g > 0)) ** 2 for _, d, g in rows)
    for name, fee in fees.items():
        go = [
            d["expected_saving_minor"] - fee > 1e-12 * max(1, d["best_minor"], fee)
            for _, d, g in rows
        ]
        gains = [(g - fee) * yes for (_, d, g), yes in zip(rows, go, strict=True)]
        out["fees"][name] = dict(
            cost=fee,
            search_share=fmean(go),
            vs_stop=fmean(gains),
            vs_all=fmean(gains) - fmean(g - fee for _, d, g in rows),
            without_largest_share=fmean(d["net_without_largest_minor"] > fee for _, d, g in rows),
        )
    return out


def assess(panel, fees):
    return summarize(observations(panel), fees)


def run():
    data = historical()["ucp_reference_checked"]
    scenarios = json.loads((ROOT / "research/us-wait-replay.json").read_bytes())["scenarios"]
    fees = {k: v["incremental_cents"][2] for k, v in scenarios.items() if k != "legacy"}
    result = assess(data, fees)
    results = [assess({k: v for k, v in data.items() if k != omit}, fees) for omit in data]
    for k, r in result["fees"].items():
        for arm in ("vs_stop", "vs_all"):
            values = [x["fees"][k][arm] for x in results]
            r["delete_one_" + arm] = [min(values), max(values)]
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
