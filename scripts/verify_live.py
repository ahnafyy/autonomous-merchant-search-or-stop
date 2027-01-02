"""Recompute live contrasts from private anonymous decision summaries."""

import json
import random
from math import isclose
from pathlib import Path
from statistics import fmean


def verify_forecast(rows, report, audit):
    """Recompute both headline benchmarks from six consecutive orders per product."""
    groups = [rows[i : i + 6] for i in range(0, len(rows), 6)]
    if len(groups) != audit["products"] or any(len(g) != 6 for g in groups):
        raise ValueError("incomplete product blocks")
    rates = [fmean(row[-1] > 0 for row in g) for g in groups]
    gross = [fmean(row[-1] for row in g) for g in groups]
    fee = report["fees"]["paid2"]["cost"]
    live_brier, base_brier, cap_benefit, caps = [], [], [], []
    for i, paths in enumerate(groups):
        base = fmean(x for j, x in enumerate(rates) if j != i)
        live_brier.append(fmean((r[1] - (r[-1] > 0)) ** 2 for r in paths))
        base_brier.append(fmean((base - (r[-1] > 0)) ** 2 for r in paths))
        cap = fmean(x for j, x in enumerate(gross) if j != i) > fee
        caps.append(cap)
        benefit = fmean((r[-1] - fee) * (r[2] > fee) for r in paths)
        cap_benefit.append(benefit - (gross[i] - fee if cap else 0))

    def interval(values):
        rng = random.Random(20261231)
        means = sorted(fmean(rng.choices(values, k=len(values))) for _ in range(2000))
        return [means[50], means[1950]]

    def check(key, value):
        stored = audit[key]
        if isinstance(value, list):
            if len(stored) != len(value):
                raise ValueError("forecast interval differs")
            pairs = zip(value, stored, strict=True)
        else:
            pairs = [(value, stored)]
        if any(not isclose(a, b, abs_tol=0.00000051, rel_tol=0) for a, b in pairs):
            raise ValueError("forecast benchmark differs: " + key)

    paired = [a - b for a, b in zip(live_brier, base_brier, strict=True)]
    check("paths", len(rows))
    check("observed_win_rate", fmean(rates))
    check("live_brier", fmean(live_brier))
    check("unconditional_brier", fmean(base_brier))
    check("live_minus_unconditional_brier", fmean(paired))
    check("brier_difference_conditional_product_bootstrap", interval(paired))
    check("predicted_gross_cents", fmean(r[2] for r in rows))
    check("observed_gross_cents", fmean(gross))
    check("fee_cents", fee)
    check("calibrated_cap_three_share", fmean(caps))
    check("live_minus_calibrated_cap_net_benefit_cents", fmean(cap_benefit))
    check("cap_difference_conditional_product_bootstrap_cents", interval(cap_benefit))


def verify(root):
    rows = json.loads((root / "decisions.json").read_bytes())
    report = json.loads((root / "live-replay.json").read_bytes())
    if len(rows) != report["paths"] or len(rows) != 180:
        raise ValueError("incomplete evaluation")

    def check(x, y):
        if not isclose(x, y, abs_tol=1e-9, rel_tol=1e-10):
            raise ValueError("live calculation differs")

    for signal, row in report["signals"].items():
        group = [x for x in rows if x[0] == signal]
        check(len(group), row["n"])
        check(fmean(x[1] for x in group), row["mean_predicted"])
        check(fmean(x[2] for x in group), row["predicted_gain"])
        check(fmean(x[-1] > 0 for x in group), row["observed"])
        check(fmean(x[-1] for x in group), row["mean_gain"])
    check(fmean((x[1] - (x[-1] > 0)) ** 2 for x in rows), report["brier"])
    for row in report["fees"].values():
        cost = row["cost"]
        benefits = [x[-1] - cost for x in rows]
        actions = [x[2] > cost for x in rows]
        value = fmean(b * s for b, s in zip(benefits, actions, strict=True))
        check(fmean(actions), row["search_share"])
        check(value, row["vs_stop"])
        check(value - fmean(benefits), row["vs_all"])
    verify_forecast(rows, report, json.loads((root / "live-forecast-audit.json").read_bytes()))
    verify_schedule(rows, report, json.loads((root / "schedule.json").read_bytes()))
    print("Verified live calibration, fee comparisons, forecast and schedule")


def verify_schedule(rows, report, schedule):
    """Each product has six adjacent permutations in the private staging file."""
    first, second, fee = schedule["serial"]
    parallel = schedule["parallel"]
    if fee != report["fees"]["paid2"]["cost"] or len(rows) != 180:
        raise ValueError("headline scenario differs")
    gains = [r[-1] for r in rows]
    skipped = [r[-1] for r in rows if r[2] <= fee]
    winning_codes = sum(max(gains[i : i + 6]) > 0 for i in range(0, len(rows), 6))
    counts = (sum(g > 0 for g in gains), winning_codes, sum(g > fee for g in gains))
    if counts != (12, 6, 10) or skipped != [0] * 6:
        raise ValueError("rare-win or skipped-call counts differ")
    ceiling = fmean(max(fee - g, 0) for g in gains)
    premium = first + second + fmean(fee if r[2] > fee else r[-1] for r in rows) - parallel
    values = (first + second, parallel, ceiling, premium)
    if tuple(round(x, 3) for x in values) != (3.899, 2.978, 1.832, 2.806):
        raise ValueError("schedule comparison differs")


if __name__ == "__main__":
    verify(Path(__file__).resolve().parent)
