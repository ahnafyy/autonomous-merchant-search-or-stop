"""Compare every returned field across runtimes on the product holdouts."""

import json
import math
import subprocess
from itertools import permutations

from agentic_shopping_search_or_stop import live_decision

from scripts.live_replay import ROOT, historical, run

JS = """
import {liveDecision} from './packages/javascript/src/recalled-search.js';
import {readFileSync} from 'node:fs';
const rows = JSON.parse(readFileSync(0, 'utf8'));
console.log(JSON.stringify(rows.map(liveDecision)));
"""


def check():
    paths = {k: list(permutations(v[0])) for k, v in historical()["ucp_reference_checked"].items()}
    fees = run()["fees"]
    inputs, expected = [], []
    for key, group in paths.items():
        history = [p for other, seq in paths.items() if other != key for p in seq]
        for a, b, _ in group:
            for scenario in fees.values():
                fee = scenario["cost"]
                inputs.append(dict(quotes=[a, b], history=history, costMinor=fee, canInspect=True))
                expected.append(
                    live_decision(quotes=[a, b], history=history, cost_minor=fee, can_inspect=True)
                )
    result = subprocess.run(
        ["node", "--input-type=module", "-e", JS],
        cwd=ROOT,
        input=json.dumps(inputs),
        text=True,
        capture_output=True,
        check=True,
    )
    for row, (py, js) in enumerate(zip(expected, json.loads(result.stdout), strict=True)):
        if py.keys() != js.keys():
            raise AssertionError("field mismatch")
        for name, x in py.items():
            if isinstance(x, float) and math.isclose(x, js[name], rel_tol=1e-12, abs_tol=1e-10):
                continue
            if x != js[name]:
                raise AssertionError((row, name))
    print(f"{len(inputs)} matched decisions across {len(fees)} scenarios")


if __name__ == "__main__":
    check()
