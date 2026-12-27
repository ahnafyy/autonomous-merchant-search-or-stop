"""Offline feasibility screen of Pricelists.org release 2026-11.2 (CC BY 4.0).

No live catalog requests, merchant rows, fitted policies or price summaries.
The manifest's USD partition is an archive partition, not a market definition.
Pass a directory containing the two manifests and the numbered USD gzip shards.
"""

import argparse
import gzip
import hashlib
import json
import math
import re
import sqlite3
import unicodedata
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

RELEASE = "2026-11.2"
DIGESTS = {
    "offers": "f2fb0360c5dd24ef6387f17febb4873c6fa1039ac3499b191e2d8182005e527a",
    "products": "5e5bf83edbcae04372bb197734f55040d1ecac3c3bff2e8ff4046ce7bb8e2ce2",
}


# Public ownership evidence in docs/shopify-public-data-audit.md.
# These aliases are a partial conservative collapse. Unmapped labels count
# separately for this upper bound; none is certified as an independent seller.
ALIASES = {
    alias: group
    for group, labels in {
        "essilorluxottica": (
            "oakley",
            "oakley standard issue",
            "ray-ban",
            "sunglass hut affiliate program",
            "glasses.com",
            "lenscrafters",
            "target optical",
        ),
        "dicks": (
            "dick's sporting goods",
            "going going gone",
            "public lands",
            "shopwss",
        ),
        "wayfair": ("wayfair", "perigold", "allmodern", "joss & main", "birch lane"),
    }.items()
    for alias in labels
}


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def archive(root, kind):
    path = root / f"{kind}.json"
    manifest = json.loads(path.read_bytes())
    if sha(path) != DIGESTS[kind] or manifest["release"] != RELEASE:
        raise ValueError("unexpected manifest")
    if manifest["license"] != "CC-BY-4.0":
        raise ValueError("unexpected archive license")
    specs = [
        f for f in manifest["currencies"]["USD"]["files"] if f["format"] == "jsonl.gz"
    ]
    if sum(f["records"] for f in specs) != manifest["currencies"]["USD"]["records"]:
        raise ValueError("incomplete manifest")
    for i, spec in enumerate(specs, 1):
        shard = root / f"{kind[:-1]}-{i:02d}.gz"
        if shard.stat().st_size != spec["bytes"] or sha(shard) != spec["sha256"]:
            raise ValueError(f"unverified shard: {shard.name}")
        count = 0
        with gzip.open(shard, "rt", encoding="utf-8") as stream:
            for line in stream:
                count += 1
                yield json.loads(line)
        if count != spec["records"]:
            raise ValueError("shard row count differs")


def name(v):
    if not isinstance(v, str):
        return ""
    return " ".join(unicodedata.normalize("NFKC", v).casefold().split())


def gtin(v):
    if not isinstance(v, str) or not re.fullmatch(r"[0-9]{8}|[0-9]{12,14}", v):
        return None
    if not any(c != "0" for c in v):
        return None
    if sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(reversed(v))) % 10:
        return None
    return v.zfill(14)


def offer(row):
    if row["currency"] != "USD":
        return "other_currency", None
    if row["in_stock"] is not True:
        return "not_explicitly_in_stock", None
    p = row["price"]
    if type(p) not in (float, int) or not math.isfinite(p) or p <= 0:
        return "invalid_price", None
    merchant = name(row["merchant_name"])
    if not merchant or not row["product_id"] or not row["offer_id"]:
        return "missing_identifier", None
    try:
        stamp = datetime.fromisoformat(row["observed_at"])
        if stamp.utcoffset() is None:
            return "missing_timezone", None
    except (ValueError, TypeError):
        return "invalid_timestamp", None
    day = stamp.astimezone(UTC).date().isoformat()
    return "eligible_name_screen", (row["offer_id"], row["product_id"], merchant, day)


def load_offers(db, rows):
    counts = Counter()
    db.execute(
        "CREATE TABLE offers (offer TEXT PRIMARY KEY, product TEXT, merchant TEXT, day TEXT)"
    )
    buf = []
    for row in rows:
        status, item = offer(row)
        counts[status] += 1
        if item:
            buf.append(item)
            if len(buf) == 10000:
                db.executemany("INSERT INTO offers VALUES (?, ?, ?, ?)", buf)
                buf.clear()
    db.executemany("INSERT INTO offers VALUES (?, ?, ?, ?)", buf)
    db.commit()
    db.execute("CREATE INDEX offer_group ON offers(product, day, merchant)")
    db.execute("""
        CREATE TABLE cells AS
        SELECT product, day, count(DISTINCT merchant) AS names
        FROM offers GROUP BY product, day
    """)
    db.execute("CREATE INDEX cell_product ON cells(product)")
    return counts


def summary(db, table, key):
    # Table and grouping are internal literals only.
    q = f"""
    SELECT count(*), count(DISTINCT {key}), min(day), max(day),
           count(DISTINCT day), coalesce(max(names), 0),
           count(CASE WHEN names >= 3 THEN 1 END),
           count(CASE WHEN names >= 4 THEN 1 END),
           count(DISTINCT CASE WHEN names >= 3 THEN {key} END),
           count(DISTINCT CASE WHEN names >= 4 THEN {key} END)
    FROM {table}
    """
    labels = (
        "product_days",
        "products",
        "first_day",
        "last_day",
        "distinct_days",
        "max_names",
        "days_3plus",
        "days_4plus",
        "products_3plus",
        "products_4plus",
    )
    result = dict(zip(labels, db.execute(q).fetchone(), strict=True))
    q = f"""
    SELECT count(*), count(CASE WHEN days >= 2 THEN 1 END),
           count(CASE WHEN days >= 30 THEN 1 END),
           coalesce(max(days), 0)
    FROM (SELECT {key}, count(*) AS days FROM {table} WHERE names >= 3 GROUP BY {key})
    """
    result.update(
        dict(
            zip(
                (
                    "keys_with_3plus",
                    "keys_repeat_3plus_days",
                    "keys_30_3plus_days",
                    "max_3plus_days",
                ),
                db.execute(q).fetchone(),
                strict=True,
            )
        )
    )
    return result


def load_products(db, rows):
    db.execute(
        "CREATE TABLE products (product TEXT PRIMARY KEY, gtin TEXT, category TEXT)"
    )
    counts = Counter()
    buf = []
    for row in rows:
        counts["rows"] += 1
        # The record's currency may also differ from its archive partition.
        counts["product_row_usd"] += row["currency"] == "USD"
        code = gtin(row["gtin"])
        counts["valid_gtin"] += code is not None
        if code:
            buf.append((row["product_id"], code, name(row["category"])))
            if len(buf) == 10000:
                db.executemany("INSERT INTO products VALUES (?, ?, ?)", buf)
                buf.clear()
    db.executemany("INSERT INTO products VALUES (?, ?, ?)", buf)
    db.commit()
    # Deliberately do not pool different product IDs to create additional sellers.
    db.execute("""
        CREATE TABLE identifiable AS
        SELECT c.product, p.gtin, c.day, c.names, p.category
        FROM cells c JOIN products p USING (product)
    """)
    db.execute("CREATE INDEX identity_gtin ON identifiable(gtin, day)")
    return counts


def identity_summary(db):
    result = summary(db, "identifiable", "product")
    result["distinct_gtins_3plus"] = db.execute(
        "SELECT count(DISTINCT gtin) FROM identifiable WHERE names>=3"
    ).fetchone()[0]
    result["distinct_gtins_4plus"] = db.execute(
        "SELECT count(DISTINCT gtin) FROM identifiable WHERE names>=4"
    ).fetchone()[0]
    result["distinct_nonempty_categories_3plus"] = db.execute(
        "SELECT count(DISTINCT category) FROM identifiable WHERE names>=3 AND category<>''"
    ).fetchone()[0]
    # A GTIN may appear with different IDs. Avoid treating duplicate IDs as independent.
    # On any day use the largest count of names on one ID without pooling sellers.
    db.execute("""
        CREATE TABLE gtin_days AS
        SELECT gtin, day, max(names) AS names FROM identifiable GROUP BY gtin, day
    """)
    result["canonical_gtin_day_screen"] = summary(db, "gtin_days", "gtin")
    result["candidate_dates_3plus"] = dict(
        db.execute(
            "SELECT day,count(*) FROM gtin_days WHERE names>=3 GROUP BY day ORDER BY day"
        )
    )
    return result


def partial_owner_summary(db):
    db.create_function("owner", 1, lambda merchant: ALIASES.get(merchant, merchant))
    # Remap only the cells which already meet the initial 3-label screen.
    db.execute("""
        CREATE TABLE owner_upper AS
        SELECT i.product, i.gtin, i.day, count(DISTINCT owner(o.merchant)) AS names
        FROM identifiable i JOIN offers o USING (product, day)
        WHERE i.names >= 3
        GROUP BY i.product, i.gtin, i.day
    """)
    db.execute("""
        CREATE TABLE owner_gtin_days AS
        SELECT gtin, day, max(names) AS names FROM owner_upper GROUP BY gtin, day
    """)
    return {
        "candidate_upper_bound": summary(db, "owner_gtin_days", "gtin"),
        "dates_3plus": dict(
            db.execute(
                "SELECT day,count(*) FROM owner_gtin_days WHERE names>=3 GROUP BY day ORDER BY day"
            )
        ),
        "dates_4plus": dict(
            db.execute(
                "SELECT day,count(*) FROM owner_gtin_days WHERE names>=4 GROUP BY day ORDER BY day"
            )
        ),
    }


def audit(root, db):
    counts = load_offers(db, archive(root, "offers"))
    result = {
        "release": RELEASE,
        "manifest_sha256": DIGESTS,
        "offer_rows_by_screen": dict(counts),
        "offer_name_screen": summary(db, "cells", "product"),
    }
    result["product_rows"] = dict(load_products(db, archive(root, "products")))
    result["identifier_screen"] = identity_summary(db)
    result["partial_owner_screen"] = partial_owner_summary(db)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("sqlite_path", type=Path)
    args = parser.parse_args()
    if args.sqlite_path.exists():
        raise FileExistsError(args.sqlite_path)
    with sqlite3.connect(args.sqlite_path) as db:
        print(json.dumps(audit(args.directory, db), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
