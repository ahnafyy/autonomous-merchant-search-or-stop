"""December 30 development screen. Offline aggregates only. Never scores policies."""

import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations
from pathlib import Path

from scripts.audit_croatian_webshops import canon, decimal_price, norm

SOURCES = ("mandis", "prima", "salus")
HEADER = [
    "naziv",
    "sifra",
    "marka",
    "jedinica_mjere",
    "cijena_za_jedinicu_mjere",
    "maloprodajna_cijena",
    "poseban_oblik_prodaje",
    "naziv_posebnog_oblika_prodaje",
    "sidrena_cijena",
    "barkod",
    "dostupnost",
]
BRANDS = {
    "cerave",
    "la roche posay",
    "vichy",
    "bioderma",
    "eucerin",
    "curaprox",
    "elmex",
    "sensodyne",
    "parodontax",
    "oral b",
}
LOREAL = {"cerave", "la roche posay", "vichy"}
ANCHORS = {
    "3337875816809": (40, False),
    "3337875816847": (100, False),
    "3337875876940": (40, True),
}


def volume(title):
    """Keep decimal separators. Reject multiple volumes and likely multipacks."""
    text = title.casefold()
    if re.search(
        r"\d\s*[x×*]\s*\d|\b(?:paket|duo|set|gratis|poklon|pack)\b|(?<![bB]5)\+\s*\d",
        text,
    ):
        return None
    hits = re.findall(r"(?<!\d)(?<!\d[.,])([0-9]+(?:[.,][0-9]+)?)\s*ml\b", text)
    return decimal_price(hits[0]) if len(hits) == 1 else None


def screen(rows):
    by_code = defaultdict(list)
    stats = Counter()
    for row in rows:
        stats["rows"] += 1
        if None in row or any(v is None for v in row.values()):
            raise ValueError("malformed record")
        key = canon(row["barkod"])
        if key:
            by_code[key].append(row)
    selected = {}
    for key, group in by_code.items():
        if len(group) != 1:
            continue
        row = group[0]
        brand = norm(row["marka"])
        if brand not in BRANDS:
            continue
        stats["unique_code_in_brand_scope"] += 1
        price = decimal_price(row["maloprodajna_cijena"])
        if not (
            price
            and re.fullmatch(
                r"[0-9]+(?:[.,][0-9]{1,2})?", row["maloprodajna_cijena"].strip()
            )
            and row["sifra"].strip()
            and norm(row["naziv"])
            and row["jedinica_mjere"].strip().lower() == "kom"
            and row["poseban_oblik_prodaje"].strip().lower() == "ne"
            and not row["naziv_posebnog_oblika_prodaje"].strip()
            and row["dostupnost"].strip().lower() == "dostupno"
        ):
            continue
        selected[key] = (brand, price, row["naziv"], volume(row["naziv"]))
    stats["eligible_label"] = len(selected)
    return selected, dict(stats)


def summarize(data):
    shared = set.intersection(*(set(data[s]) for s in SOURCES))
    reasons, brands, bands, pairs, prices = (Counter() for _ in range(5))
    anchors = {}
    distinct_title_counts = Counter()
    pair_ties = Counter()
    outside = Counter()

    for k in sorted(shared):
        rows = [data[s][k] for s in SOURCES]
        brand, _, _, size = rows[0]
        if any(r[0] != brand for r in rows):
            reasons["brand_disagreement"] += 1
        elif any(r[3] is None for r in rows):
            reasons["volume_missing_or_pack_ambiguous"] += 1
        elif any(r[3] != size for r in rows):
            reasons["different_volume"] += 1
        else:
            brands[brand] += 1
            distinct_title_counts[str(len({norm(r[2]) for r in rows}))] += 1

            median = sorted(r[1] for r in rows)[1]
            bands[
                "below_25"
                if median < 25
                else "25_to_under_100"
                if median < 100
                else "at_least_100"
            ] += 1
            prices[str(len({r[1] for r in rows}))] += 1
            for a, b in combinations(SOURCES, 2):
                if data[a][k][1] == data[b][k][1]:
                    pair_ties[f"{a}_{b}"] += 1
                    if brand not in LOREAL:
                        outside[f"{a}_{b}"] += 1
                if norm(data[a][k][2]) == norm(data[b][k][2]):
                    pairs[f"{a}_{b}"] += 1
            if k[1:] in ANCHORS:
                ml, spf = ANCHORS[k[1:]]
                anchors[k[1:]] = (
                    brand == "la roche posay"
                    and size == Decimal(ml)
                    and all(
                        "cicaplast" in norm(title).split()
                        and re.search(r"\b(?:baume|balzam)\b", norm(title)) is not None
                        and "b5" in norm(title).split()
                        and (
                            re.findall(r"\bspf\s*(\d+)", norm(title))
                            == (["50"] if spf else [])
                        )
                        for _, _, title, _ in rows
                    )
                )
    return {
        "shared_labels": len(shared),
        "distinct_title_counts": dict(distinct_title_counts),
        "paired_same_price": dict(pair_ties),
        "paired_same_price_without_loreal": dict(outside),
        "losses": dict(reasons),
        "matched_ml": brands.total(),
        "brands": dict(brands),
        "without_loreal": sum(n for b, n in brands.items() if b not in LOREAL),
        "median_eur": dict(bands),
        "distinct_prices": dict(prices),
        "same_normalized_title": dict(pairs),
        "anchor_cues": anchors,
    }


def audit(root, plan):
    data, counts = {}, {}
    if plan["date"] != "2026-12-30":
        raise ValueError("wrong publication date")
    for source in SOURCES:
        (receipt,) = [r for r in plan["csv_receipts"] if r["source"] == source]
        path = root / (source + ".csv")
        if (
            receipt["returncode"]
            or not receipt["receipt"].startswith("200 ")
            or "20261230T" not in receipt["url"]
            or hashlib.sha256(path.read_bytes()).hexdigest() != receipt["sha256"]
        ):
            raise ValueError("unexpected source or bytes")
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f, delimiter=";", strict=True)
            if reader.fieldnames != HEADER:
                raise ValueError("unexpected columns")
            data[source], counts[source] = screen(reader)
    return {
        "date": plan["date"],
        "scope": "exploratory only",
        "sources": counts,
        "intersection": summarize(data),
    }


if __name__ == "__main__":
    print(
        json.dumps(
            audit(Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())),
            sort_keys=True,
            indent=2,
        )
    )
