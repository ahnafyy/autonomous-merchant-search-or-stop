"""Refresh the evidence shared by all four READMEs from paperkit output."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ("README.md", "packages/python/README.md", "packages/javascript/README.md",
         "data/ucp/README.md")
START = "<!-- ucp-results:start -->"
END = "<!-- ucp-results:end -->"


def evidence(data):
    replay = data["results"]["ucp_direct_panels"]["pandora_replay"]
    passed = {c["id"] for c in data["claims"] if c["passed"]}
    if not {"UCP-DEPTH-CONTROL-001", "UCP-PANDORA-REPLAY-001"} <= passed:
        raise ValueError("Regenerate and verify the replay claims before updating the docs.")
    audit = data["results"]["identity_audit"]
    middle = audit["deletion"][1]
    split = list(audit["split_pilots"].values())
    count = sum(run["variants"] for run in split)
    calls = sum(run["calls"] for run in [audit["title_pilot"], audit["edition_pilot"], *split])
    rows = [
        START,
        "## What the replay found",
        "",
        "**Exploratory historical results.** Some merchant codes join unrelated products.",
        "A parent listing minimum could also stand in for an individual variant price.",
        "These comparisons cannot establish realized savings on an identical purchase.",
        "",
        f"On {replay['held_out_product_count']:,} held-out UCP SKUs, the learned policy beat",
        "exhaustive search on normalized cost across all three modeled workloads.",
        "Calibration chose a two-seller cap each time. Every paired 95% interval",
        "for the normalized difference against that cap included zero.",
        "",
        "| Fee per inspection | Adaptive | Fixed cap | Search all |",
        "| ---: | ---: | ---: | ---: |",
    ]
    for cost, study in zip(replay["cost_results"], replay["controls"], strict=True):
        if study["scenario"] != cost["cost_scenario"] or study["fixed_k"] != 2:
            raise ValueError("Review the scenario labels and cap before updating the docs.")
        values = [cost["inspection_cost_usd"]]
        values.extend(study["arms"][a]["usd"] for a in ("adaptive", "fixed", "search_all"))
        rows.append("| " + " | ".join(f"${v:.2f}" for v in values) + " |")
    rows.extend([
        "",
        "The table shows mean modeled dollars per SKU, including inspection fees.",
        "Normalized cost divides each total by its deck median before averaging.",
        "At the lowest fee, exhaustive search costs less in dollars. The fixed-cap",
        "comparison is exploratory. The intervals leave the advantage of adapting",
        "to observed prices unresolved.",
        "",
        f"At the modeled ${middle['fee_usd']:.2f} fee, the fixed cap costs less than exhaustion.",
        f"The all-pairs ranking can flip by dropping {middle['minimum_removed']}",
        f"whole codes, or {middle['minimum_flagged_removed']} when only flagged codes",
        "are eligible for removal. Removing every flagged code preserves the ranking.",
        "",
        f"Five development runs made {calls} live catalog searches. Among {count} variants",
        "in the last three runs, none had both recognized new condition and single-pack",
        "evidence. All live runs are excluded from policy scoring.",
        "",
        "[Methods and paired intervals](https://ahnafyy.github.io/"
        "autonomous-merchant-search-or-stop/paper/#results)",
        END,
    ])
    return "\n".join(rows)


def main():
    data = json.loads((ROOT / "artifacts/site-data.json").read_text(encoding="utf-8"))
    block = evidence(data)
    for name in FILES:
        path = ROOT / name
        old = path.read_text(encoding="utf-8")
        if old.count(START) != 1 or old.count(END) != 1 or old.index(END) < old.index(START):
            raise ValueError(f"Missing or misplaced evidence markers in {name}")
        new = old[:old.index(START)] + block + old[old.index(END) + len(END):]
        if "--check" in sys.argv:
            if old != new:
                raise SystemExit(f"Stale evidence in {name}. Run python scripts/sync_readmes.py")
        else:
            path.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()
