"""Offline discovery only. Recover individual ISBN leads before seeking additional sellers."""

from __future__ import annotations

import gzip
import json
import re
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from autonomous_shopping_optimizer.variant_evidence import gtin, operator_key

from scripts.catalog_pilot import DATA, preflight
from scripts.edition_pilot import title_key

PANEL = "panel-2026-09-02-expanded.jsonl.gz"


def eligible_pins(data):
    inventory = json.loads((data / "inventory-declared-capability-2026-08-02.json").read_text())
    pins = {}
    for entry in inventory["endpoints"]:
        domain = entry["merchant_id"]
        try:
            pins.update(preflight({"domains": [domain]}, data))
        except ValueError as exc:
            if str(exc) != f"ineligible domain: {domain}":
                raise
    return pins


def index(records, pins):
    """Count distinct transports, retaining domain-level title sets for later review."""
    titles = defaultdict(lambda: defaultdict(set))
    all_codes = set()
    for item in records:
        sku, domain = item["sku"], item["domain"]
        all_codes.add(sku)
        if domain in pins:
            titles[sku][domain].add(title_key(item.get("title")))
    counts = Counter(len({pins[d] for d in group}) for group in titles.values())
    counts[0] = len(all_codes) - len(titles)
    return titles, dict(sorted(counts.items()))


def isbn_pairs(titles, pins, excluded):
    """Only route pairs for research. Never pool on a common third listing or on price."""
    for code, group in sorted(titles.items()):
        if not (len(code) == 13 and code.startswith(("978", "979")) and gtin(code)):
            continue
        if gtin(code) in excluded:
            continue
        for a, b in combinations(sorted(group), 2):
            if (
                pins[a] == pins[b]
                or operator_key(a) == operator_key(b)
                or len(group[a]) != 1
                or len(group[b]) != 1
            ):
                continue
            left, right = next(iter(group[a])), next(iter(group[b]))
            shared = set(re.findall(r"\w+", left)) & set(re.findall(r"\w+", right))
            if not any(
                w.isalpha()
                and len(w) >= 4
                and w
                not in {
                    "book",
                    "hardback",
                    "hardcover",
                    "paperback",
                    "edition",
                    "softcover",
                    "with",
                    "from",
                    "this",
                    "that",
                    "your",
                    "large",
                    "print",
                }
                for w in shared
            ):
                continue
            yield code, a, b, left == right


def report(data=DATA, plans=Path("research/pilots")):
    pins = eligible_pins(data)
    with gzip.open(data / PANEL, "rt", encoding="utf-8") as stream:
        titles, counts = index(map(json.loads, stream), pins)
    excluded = set()
    for path in plans.glob("books-*.json"):
        for book in json.loads(path.read_text()).get("editions", []):
            excluded.add(gtin(book["isbn"]))
    pairs = list(isbn_pairs(titles, pins, excluded))
    # Count only otherwise distinct pairs, leaving the original transport
    # histogram intact for comparison with earlier discovery passes.
    vetoed = sum(
        len({pins[d] for d in group}) == 2 and len({operator_key(d) for d in group}) == 1
        for group in titles.values()
    )
    return {
        "two_transport_codes_with_common_operator": vetoed,
        "scope": "historical discovery only, ownership and current access unverified",
        "pinned_domains": len(pins),
        "codes_by_transport_count": counts,
        "unattempted_isbn_pairs": len(pairs),
        "different_wording_pairs": sum(not same for _, _, _, same in pairs),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
