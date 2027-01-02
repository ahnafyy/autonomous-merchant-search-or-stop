"""Date concentration of development leads. Does not read or score offers."""

import json
from pathlib import Path


def exposure(counts):
    if not counts or any(type(v) is not int or v <= 0 for v in counts.values()):
        raise ValueError("expected positive product-day counts")
    n = sum(counts.values())
    h = sum((v / n) ** 2 for v in counts.values())
    return {
        "product_days": n,
        "top_two_share": sum(sorted(counts.values())[-2:]) / n,
        "equivalent_equal_dates": 1 / h,
        "half_width_per_cent_date_sd": 1.96 * h**0.5,
    }


def audit(data):
    block = data["partial_owner_screen"]
    result = {}
    for k in ("3plus", "4plus"):
        stats = exposure(block["dates_" + k])
        if stats["product_days"] != block["candidate_upper_bound"]["days_" + k]:
            raise ValueError("date counts disagree with archived total")
        result[k] = stats
    return result


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    source = root / "research/pricelists-2026-11.2-feasibility.json"
    print(json.dumps(audit(json.loads(source.read_bytes())), indent=2))
