"""Recompute live contrasts from private anonymous decision summaries."""

import json
from math import isclose
from pathlib import Path
from statistics import fmean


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
    print("Verified live calibration and fee comparisons")


if __name__ == "__main__":
    verify(Path(__file__).resolve().parent)
