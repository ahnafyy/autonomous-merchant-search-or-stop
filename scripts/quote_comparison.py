"""Rebuild the offline check from historical inputs, without publishing individual gaps."""

import json
from collections import Counter
from itertools import permutations
from statistics import fmean

from scripts.live_replay import assess
from scripts.quote_check import replay, score
from scripts.verify_us_groups import ROOT, historical


def compare(panel, fee):
    triples = [sorted(days[0]) for days in panel.values()]
    blocks = [
        [(a == b, max(0, min(a, b) - c)) for a, b, c in permutations(prices)]
        for prices in triples
    ]
    means = [fmean(g for _, g in block) for block in blocks]
    data = dict(
        counts=dict(Counter(
            "000" if a == c else "001" if a == b else "011" if b == c else "012"
            for a, b, c in triples
        )),
        fee=fee,
        training_lower_bound=int((sum(means) - max(means)) / (len(means) - 1)),
        mean_win={
            label: fmean(g for block in blocks for t, g in block if t == tied and g)
            for label, tied in (("tie", True), ("different", False))
        },
    )
    result = score(blocks, fee)
    if replay(data) != {k: round(v, 6) for k, v in result.items()}:
        raise ValueError("aggregate check differs from individual decisions")
    old = assess(panel, {"fee": fee})
    return data, dict(**replay(data), original_brier=round(old["brier"], 6),
                      original_vs_three=round(old["fees"]["fee"]["vs_all"], 6))


def run():
    panels = historical()
    fee = json.loads((ROOT / "research/live-replay.json").read_bytes())["fees"]["paid2"]["cost"]
    output = {}
    for name in ("ucp_reference_checked", "ucp_unique_title", "ucp_queue"):
        subset = {k: d for k, d in panels[name].items() if len(d[0]) == 3}
        data, result = compare(subset, fee)
        if name == "ucp_reference_checked":
            output["counts_input"] = data
        output[name] = result
    return output


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
