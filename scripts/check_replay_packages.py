"""Compare both package predictions and the paper's equal-SKU aggregates."""

import json
import math
import subprocess
from collections import defaultdict
from pathlib import Path
from statistics import fmean

from agentic_shopping_search_or_stop import ucp_replay_action
from autonomous_shopping_optimizer.controls import paths
from autonomous_shopping_optimizer.hidden_card_study import split_panel_decks
from autonomous_shopping_optimizer.ucp_pandora import build_ucp_panel_series

ROOT = Path(__file__).resolve().parents[1]


def main():
    config = json.loads((ROOT / "research/hidden-card-analysis.json").read_text())
    data = json.loads((ROOT / "artifacts/site-data.json").read_text())
    replay = data["results"]["ucp_direct_panels"]["pandora_replay"]
    decks, _ = build_ucp_panel_series(ROOT / "data/ucp", config["ucp_pandora_observation_dates"])
    _, held = split_panel_decks(
        decks, seed=config["random_seed"], calibration_fraction=config["calibration_fraction"]
    )
    outcomes = defaultdict(lambda: defaultdict(list))
    cases = {}
    runs = 0
    for sku, median, sellers, prices in paths(held, config):
        for row in replay["cost_results"]:
            scenario = row["cost_scenario"]
            runs += 1
            for inspected, best in enumerate(prices, 1):
                key = (scenario, inspected, sellers, prices[0], best)
                if key not in cases:
                    cases[key] = ucp_replay_action(
                        scenario=scenario, inspected=inspected, sellers=sellers,
                        first_minor=prices[0], best_minor=best, can_inspect=True,
                    )
                if cases[key] == "STOP":
                    total = best + inspected * row["inspection_cost_minor"]
                    outcomes[scenario][sku].append((total / median, total / 100, inspected))
                    break
            else:
                raise ValueError("Policy exceeded the horizon")
    for study in replay["controls"]:
        group = outcomes[study["scenario"]]
        if len(group) != study["clusters"]:
            raise ValueError("Unexpected cluster count")
        for i, metric in enumerate(("normalized", "usd", "reveals")):
            actual = fmean(fmean(x[i] for x in rows) for rows in group.values())
            expected = study["arms"]["adaptive"][metric]
            if not math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError((study["scenario"], metric, actual, expected))
    subprocess.run(
        ["node", "--input-type=module", "-e", """
          import { readFileSync } from "node:fs";
          import { ucpReplayAction } from "agentic-shopping-search-or-stop";
          for (const [[scenario, inspected, sellers, firstMinor, bestMinor], expected]
               of JSON.parse(readFileSync(0, "utf8"))) {
            const input = {scenario, inspected, sellers, firstMinor, bestMinor, canInspect: true};
            if (ucpReplayAction(input) !== expected) throw Error(JSON.stringify(input));
          }
        """],
        input=json.dumps(list(cases.items())), text=True, cwd=ROOT / "packages/javascript",
        check=True,
    )
    print(f"Matched {runs:,} replay paths and {len(cases):,} distinct decision inputs.")


if __name__ == "__main__":
    main()
