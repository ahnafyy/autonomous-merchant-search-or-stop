"""Offline aggregate diagnostic. Credit Pricify (https://pricify.ai), CC BY 4.0."""

import hashlib
import json
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import median

from scripts.audit_croatian_webshops import canon

REVISION = "9da85f23a3f9847f5141842992456ae1d9aedae0"
PATH = "data/2026/W52/json/cpu.live.json"
SHA256 = "c98dd3eaadc8668d11eeedb40f14875b9e7a3452cf03bb85426b0b7154641e52"


def summarize(rows):
    counts = Counter(p["retailers_in_stock_end"] for p in rows)
    codes = Counter(canon(p["upc"] or "") for p in rows)
    parts = Counter((p["maker"], p["part_number"]) for p in rows)
    candidates = []
    for p in rows:
        last = p["daily"][-1]
        if (last["date"], last["retailers_in_stock"], last["shops_in_stock"], last["low"]) != (
            "2026-12-27",
            p["retailers_in_stock_end"],
            p["shops_in_stock_end"],
            p["week_close"],
        ):
            raise ValueError("inconsistent Sunday record")
        code = canon(p["upc"] or "")
        if (
            code
            and codes[code] == 1
            and p["maker"]
            and p["part_number"]
            and parts[p["maker"], p["part_number"]] == 1
            and last["retailers_in_stock"] >= 3
            and last["shops_in_stock"] == 0
            and last["low_store"]
            and "(in store)" not in last["low_store"].lower()
            and last["low"]
            and p["typical_price_end"]
            and 0 < last["low"] <= p["typical_price_end"]
        ):
            candidates.append(p)
    # Only when exactly three retailer minima enter the median is it the
    # second-lowest price. No values imputed for any other retailer count.
    gaps = [
        p["typical_price_end"] - p["week_close"]
        for p in candidates
        if p["retailers_in_stock_end"] == 3
    ]
    screened = Counter(p["retailers_in_stock_end"] for p in candidates)
    return {
        "products": len(rows),
        "distinct_valid_codes": len(set(codes) - {None}),
        "retailer_counts": dict(counts),
        "screened_counts": dict(screened),
        "three_gap_sum_usd": str(sum(gaps, Decimal(0))),
        "three_ties": gaps.count(0),
        "three_largest_gap_usd": str(max(gaps)) if gaps else None,
        "three_median_last_reveal_usd_if_complete": (
            round(float(median(gaps) / 3), 6) if gaps else None
        ),
        "three_leave_largest_out_mean_usd_if_complete": (
            round(float((sum(gaps) - max(gaps)) / (3 * (len(gaps) - 1))), 6)
            if len(gaps) > 1
            else None
        ),
        "three_mean_last_reveal_usd_if_complete": (
            round(float(sum(gaps) / (3 * len(gaps))), 6) if gaps else None
        ),
    }


def report(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("expected original W52 CPU release")
    doc = json.loads(data, parse_float=Decimal)
    return {
        "source": f"https://github.com/pricify-ai/pc-hardware-prices/blob/{REVISION}/{PATH}",
        "credit": "Pricify (https://pricify.ai), CC BY 4.0. Filtered, aggregated and transformed.",
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "sha256": SHA256,
        "bytes": len(data),
        "generated": doc["generated"],
        "scope": "Exclude entire release file from confirmation. No seller-level decks.",
        **summarize(doc["products"]),
    }


if __name__ == "__main__":
    print(json.dumps(report(Path(sys.argv[1])), indent=2, sort_keys=True))
