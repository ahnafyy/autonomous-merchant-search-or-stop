"""Audit the published Zalize Shopify sample for multi-merchant study feasibility.

This is an offline, exploratory audit, not an offer-identity adjudication or
policy score. Download the two CSVs from the pinned upstream revision yourself.
No raw merchant rows are emitted.
"""

import argparse
import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path


def normalized(value):
    return re.sub(r"[^\w]+", " ", unicodedata.normalize("NFKC", value).lower()).strip()


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def cross_store_groups(rows, fields):
    groups = defaultdict(set)
    for row in rows:
        key = tuple(normalized(row[field]) for field in fields)
        if all(key):
            groups[key].add(row["store_domain"])
    return sum(len(stores) > 1 for stores in groups.values())


def audit(catalog, changes):
    catalog_keys = {(row["store_domain"], row["variant_id"]) for row in catalog}
    return {
        "catalog_rows": len(catalog),
        "store_domains": len({row["store_domain"] for row in catalog}),
        "snapshot_dates": sorted({row["fetched_at"][:10] for row in catalog}),
        "country_guesses": dict(Counter(row["country_guess"] for row in catalog)),
        "sku_present": sum(bool(row["sku"].strip()) for row in catalog),
        "available": sum(row["available"].lower() == "true" for row in catalog),
        "cross_store_normalized_title_groups": cross_store_groups(catalog, ("title",)),
        "cross_store_normalized_title_variant_groups": cross_store_groups(
            catalog, ("title", "variant_title")
        ),
        "cross_store_normalized_vendor_title_variant_groups": cross_store_groups(
            catalog, ("vendor", "title", "variant_title")
        ),
        "cross_store_normalized_sku_groups": cross_store_groups(catalog, ("sku",)),
        "change_rows": len(changes),
        "change_store_domains": len({row["store"] for row in changes}),
        "change_dates": sorted({row["date"] for row in changes}),
        "change_types": dict(Counter(row["change_type"] for row in changes)),
        "change_rows_linking_catalog_variant": sum(
            (row["store"], row["variant_id"]) in catalog_keys for row in changes
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("changes", type=Path)
    args = parser.parse_args()
    result = audit(read_rows(args.catalog), read_rows(args.changes))
    result["input_sha256"] = {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (args.catalog, args.changes)
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
