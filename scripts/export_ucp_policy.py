"""Export the three frozen UCP policies without bundling any seller observations."""

import json
import sys
from pathlib import Path

from autonomous_shopping_optimizer.hidden_card_study import (
    fit_empirical_policy,
    scenario_cost_minor,
    split_panel_decks,
)
from autonomous_shopping_optimizer.ucp_pandora import build_ucp_panel_series

ROOT = Path(__file__).resolve().parents[1]


def export():
    config = json.loads((ROOT / "research/hidden-card-analysis.json").read_text())
    decks, _ = build_ucp_panel_series(
        ROOT / "data/ucp", config["ucp_pandora_observation_dates"]
    )
    seed = config["random_seed"]
    train, _ = split_panel_decks(
        decks, seed=seed, calibration_fraction=config["calibration_fraction"]
    )
    data = json.loads((ROOT / "artifacts/site-data.json").read_text())
    replay = data["results"]["ucp_direct_panels"]["pandora_replay"]
    width = config["relative_price_bin_basis_points"]
    model = {"width": width, "limit": config["maximum_reveals"], "scenarios": {}}
    for scenario, result in zip(config["cost_scenarios"], replay["cost_results"], strict=True):
        cost, _ = scenario_cost_minor(scenario)
        policy = fit_empirical_policy(
            train, seed=seed, permutations=config["permutations_per_product"],
            inspection_cost_minor=cost, maximum_reveals=model["limit"], bin_basis_points=width,
        )
        if (scenario["id"] != result["cost_scenario"]
                or float(cost / 100) != result["inspection_cost_usd"]
                or len(policy.continue_states) != result["adaptive_continue_state_count"]):
            raise ValueError("Policy and evidence disagree")
        model["scenarios"][scenario["id"]] = sorted(policy.continue_states)
    payload = json.dumps(model, separators=(",", ":")) + "\n"
    for relative in (
        "packages/python/src/agentic_shopping_search_or_stop/policy.json",
        "packages/javascript/src/policy.json",
    ):
        path = ROOT / relative
        if "--check" in sys.argv:
            if path.read_text() != payload:
                raise SystemExit(f"Regenerate {relative}")
        else:
            path.write_text(payload)


if __name__ == "__main__":
    export()
