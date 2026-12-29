"""Offline historical coverage audit of Datafiniti Electronic Products v1.

Run with Python 3.11+ and the original archive. Emit aggregates only.
"""

import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from urllib.parse import urlsplit

PIN = "25f2aa4aa83af4a382a858fdc5a3d828e1bb5d7d21f3accff5d271a3ac430e0e"
MEMBER = "DatafinitiElectronicsProductsPricingData.csv"


def key_candidate(keys, upc, ean):
    """Require an intact standalone barcode. Rounded fields can only veto it."""
    tokens = {k.strip() for k in keys.split(",") if re.fullmatch(r"[0-9]{12,14}", k.strip())}
    ids = {k.zfill(14) for k in tokens}
    if len(ids) != 1:
        return None
    key = ids.pop()
    if (
        not int(key)
        or sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(reversed(key))) % 10
    ):
        return None
    for field in (upc.strip(), ean.strip()):
        if not field:
            continue
        if re.fullmatch(r"[0-9]{11,14}", field):
            if field.zfill(14) != key:
                return None
        elif re.fullmatch(r"[1-9](?:\.[0-9]+)?E\+1[0-3]", field):
            if Decimal(key).quantize(Decimal(field), rounding=ROUND_HALF_UP) != Decimal(field):
                return None
        else:
            return None
    return key


def merchant(name):
    token = re.sub("[^a-z0-9]", "", name.strip().casefold().removesuffix(".com"))
    # Conservative sensitivity grouping. No assertion of common legal ownership.
    return {"beachcamera": "buydig"}.get(token, token)


def counts(cells):
    days = defaultdict(set)
    result = {}
    for n in (3, 4):
        days.clear()
        for (key, day), sellers in cells.items():
            if len(sellers) >= n:
                days[key].add(day)
        result[f"at_least_{n}"] = {
            "product_days": sum(map(len, days.values())),
            "products": len(days),
            "max_distinct_days_per_product": max(map(len, days.values()), default=0),
            "distinct_dates": len(set().union(*days.values())),
        }
    return result


def quotes(row):
    price = row["prices.amountMin"].strip()
    if not (
        row["prices.currency"] == "USD"
        and row["prices.availability"].strip().lower() in {"in stock", "yes", "true"}
        and row["prices.condition"].strip().lower() == "new"
        and row["prices.isSale"].strip().lower() == "false"
        and re.fullmatch(r"[0-9]+(?:\.[0-9]{1,2})?", price)
        and re.fullmatch(r"[0-9]+(?:\.[0-9]{1,2})?", row["prices.amountMax"].strip())
        and Decimal(price) > 0
        and Decimal(price) == Decimal(row["prices.amountMax"])
        and row["prices.merchant"].strip()
    ):
        return None
    return Decimal(price)


def observations(records):
    stats = Counter()
    products = set()
    labels = defaultdict(set)
    candidates = defaultdict(list)
    bindings = defaultdict(set)
    for record in records:
        stats["parsed_rows"] += 1
        if len(record) != 31 or any(record[26:]):
            stats["malformed_or_populated_overflow"] += 1
            continue
        row = dict(zip(HEADERS, record[:26], strict=True))
        prod = row["id"].strip()
        products.add(prod)
        stats["upc_scientific_notation"] += int("E+" in row["upc"])
        price = quotes(row)
        if price is None or not prod:
            continue
        stats["price_screen_rows"] += 1
        dates = {
            datetime.strptime(t.strip(), "%Y-%m-%dT%H:%M:%SZ")
            for t in row["prices.dateSeen"].split(",")
        }
        label = row["prices.merchant"].strip().casefold()
        for t in dates:
            labels[prod, t.date()].add(label)
        key = key_candidate(row["keys"], row["upc"], row["ean"])
        name = merchant(label)
        model = row["manufacturerNumber"].strip().casefold()
        brand = row["brand"].strip().casefold()
        if not all((key, name, model, brand)):
            continue
        bindings[key].add((prod, brand, model))
        hosts = {urlsplit(u.strip()).hostname for u in row["prices.sourceURLs"].split(",")}
        if None in hosts or len(hosts) != 1:
            continue
        host = hosts.pop().removeprefix("www.")
        stats["single_key_model_host_rows"] += 1
        for t in dates:
            candidates[key, t.date(), name].append((t, host, price, label))
    stats["product_ids_in_structurally_valid_rows"] = len(products)
    return stats, labels, candidates, bindings


HEADERS = [
    "id",
    "prices.amountMax",
    "prices.amountMin",
    "prices.availability",
    "prices.condition",
    "prices.currency",
    "prices.dateSeen",
    "prices.isSale",
    "prices.merchant",
    "prices.shipping",
    "prices.sourceURLs",
    "asins",
    "brand",
    "categories",
    "dateAdded",
    "dateUpdated",
    "ean",
    "imageURLs",
    "keys",
    "manufacturer",
    "manufacturerNumber",
    "name",
    "primaryCategories",
    "sourceURLs",
    "upc",
    "weight",
]


def summarize(stats, labels, candidates, bindings):
    merged = defaultdict(set)
    single = defaultdict(set)
    platforms = defaultdict(set)
    timed = defaultdict(set)
    for (key, day, name), rows in candidates.items():
        if len(bindings[key]) != 1:
            continue
        merged[key, day].add(name)
        if len(rows) != 1:
            stats["excluded_multi_observation_merchant_days"] += 1
            continue
        time, host, _, _ = rows[0]
        single[key, day].add(name)
        platforms[key, day].add(host)
        timed[key, time].add(host)
    simultaneous = {(k, t.date()) for (k, t), hosts in timed.items() if len(hosts) >= 3}
    diversity = {}
    for n in (3, 4):
        days = [cell for cell, sellers in single.items() if len(sellers) >= n]
        diversity[f"at_least_{n}_merchant_labels"] = {
            "first_day": min((str(day) for _, day in days), default=None),
            "last_day": max((str(day) for _, day in days), default=None),
            "product_days_by_host_count": dict(Counter(len(platforms[cell]) for cell in days)),
        }
    return {
        "host_diversity": diversity,
        "scope": "historical development only, no scoring",
        "rows_and_exclusions": dict(stats),
        "provider_id_and_merchant_label": counts(labels),
        "key_with_partial_alias_collapse": counts(merged),
        "single_observation_per_merchant_day": counts(single),
        "distinct_source_hosts_after_single_observation_filter": counts(platforms),
        "three_hosts_same_recorded_timestamp_product_days": len(simultaneous),
    }


def audit(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != PIN:
            raise ValueError("unexpected archive digest")
    csv.field_size_limit(8_000_000)
    with zipfile.ZipFile(path) as archive, archive.open(MEMBER) as raw:
        reader = csv.reader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""))
        if next(reader) != HEADERS + [""] * 5:
            raise ValueError("unexpected header")
        return summarize(*observations(reader))


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1])), indent=2, sort_keys=True))
