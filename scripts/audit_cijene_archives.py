"""Offline, development-only coverage screen for two anonymous Cijene archives.

No network, policy scoring, or release of row-level offers. Store/owner
selection is independent of price. Archive bytes are pinned before reading.
"""
import argparse
import csv
import io
import json
import re
import unicodedata
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

# Conservative group mapping, independently documented in the accompanying
# research note. Plodine is retained only for the chain-level upper bound.
OWNERS = {
    "konzum": "fortenova",
    "kaufland": "schwarz",
    "lidl": "schwarz",
    "spar": "aspiag",
    "tommy": "tommy",
    "studenac": "enterprise-investors",
    "eurospin": "eurospin",
}
CHAINS = sorted(set(OWNERS) | {"plodine"})


def digest(path):
    with open(path, "rb") as f:
        return sha256_file(f)


def sha256_file(f):
    h = sha256()
    for chunk in iter(lambda: f.read(1024 * 1024), b""):
        h.update(chunk)
    return h.hexdigest()


def canonical_gtin(value):
    value = value.strip()
    if len(value) not in (8, 12, 13, 14) or not value.isascii() or not value.isdigit():
        return None
    if sum(int(c) * (3 if i % 2 else 1)
           for i, c in enumerate(reversed(value))) % 10:
        return None
    # Exclude restricted circulation codes, variable-weight (leading 2),
    # all-zero identifiers and retailer-local numeric identifiers under 8 digits.
    if (not int(value) or value.startswith(("2", "02"))
            or value.zfill(14).startswith(("0000002", "020"))):
        return None
    return value.zfill(14)


def positive(value):
    try:
        d = Decimal(value.replace(",", "."))
        return d if d.is_finite() and d > 0 else None
    except InvalidOperation:
        return None


def normalize(value):
    return " ".join(re.findall(r"[\w]+", unicodedata.normalize("NFKC", value).casefold()))


def package(name):
    """A deliberately narrow title-visible weight/volume signal, not identity proof."""
    text = unicodedata.normalize("NFKC", name).casefold()
    # Multipacks, multiple sizes, and count/percentage ambiguity stay out
    # of the strict size-corroborated screen.
    if re.search(r"\d\s*[x×]\s*\d|\d\s*\+\s*\d|\d\s*(?:kom|pcs)\b", text):
        return None
    matches = re.findall(r"(?<!\d)(\d+(?:[.,]\d+)?)\s*(kg|ml|cl|dl|g|l)\b", text)
    if len(matches) != 1:
        return None
    amount, unit = matches[0]
    scale = {"kg": 1000, "g": 1, "l": 1000, "dl": 100, "cl": 10, "ml": 1}
    quantity = positive(amount)
    if quantity is None:
        return None
    return ("mass" if unit in ("g", "kg") else "volume", quantity * scale[unit])


def rows(z, chain, table):
    with z.open(f"{chain}/{table}.csv") as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""))


def store_prices(z, chain, sid):
    """Avoid constructing dictionaries for the millions of nonselected rows."""
    with z.open(f"{chain}/prices.csv") as f:
        reader = csv.reader(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""))
        fields = next(reader)
        store_index = fields.index("store_id")
        for row in reader:
            if len(row) != len(fields):
                raise ValueError(f"Malformed {chain} price row")
            if row[store_index] == sid:
                yield dict(zip(fields, row, strict=True))


def select_stores(z, chains=CHAINS):
    result = {}
    for chain in chains:
        if f"{chain}/stores.csv" not in z.namelist():
            continue
        stores = [(r["store_id"], normalize(r["address"])) for r in rows(z, chain, "stores")
                  if normalize(r["city"]) == "zagreb" and normalize(r["address"])]
        if stores:
            result[chain] = min(stores)
    return result


def scan(z, pins):
    """Reject every ambiguous store-GTIN, not just the more expensive row."""
    still = {c: (sid, addr) for c, (sid, addr) in pins.items()
             if f"{c}/stores.csv" in z.namelist()
             and any(r["store_id"] == sid and normalize(r["address"]) == addr
                     and normalize(r["city"]) == "zagreb" for r in rows(z, c, "stores"))}
    decks = defaultdict(dict)
    summary = {}
    for chain, (sid, _) in still.items():
        products = {}
        duplicate_ids = set()
        for row in rows(z, chain, "products"):
            pid = row["product_id"]
            if pid in products:
                duplicate_ids.add(pid)
            products[pid] = row
        selected = defaultdict(list)
        counts = Counter()
        for row in store_prices(z, chain, sid):
            counts["store_price_rows"] += 1
            p = products.get(row["product_id"])
            if p is None or row["product_id"] in duplicate_ids:
                counts["unjoined_or_duplicate_product_id"] += 1
                continue
            key = canonical_gtin(p["barcode"])
            if key is None:
                counts["invalid_or_excluded_barcode"] += 1
                continue
            selected[key].append((row, p))
        for key, candidates in selected.items():
            if len(candidates) != 1:
                counts["duplicate_gtin_keys"] += 1
                continue
            row, p = candidates[0]
            price = positive(row["price"])
            if price is None:
                counts["invalid_price"] += 1
                continue
            # The primary price field is not the special price or unit price.
            available = row.get("available", "")
            if available not in {"0", "1", ""}:
                counts["invalid_availability"] += 1
                continue
            counts[{"0": "explicit_unavailable", "1": "explicit_available",
                    "": "unknown_availability"}[available]] += 1
            if available == "0":
                continue
            if not normalize(p["name"]):
                counts["missing_title"] += 1
                continue
            decks[key][chain] = {
                "price": price, "availability": available, "title": normalize(p["name"]),
                "size": package(p["name"]), "category": p["category"].strip(),
            }
        summary[chain] = dict(sorted(counts.items()))
    return decks, summary, sorted(still)


def owner_rows(deck, owners=OWNERS):
    # For each owner select a single fixed chain (lexically first declared).
    # Do not substitute a different chain when its sibling has no quote.
    return {owner: deck[c] for owner in set(owners.values())
            if (c := min(k for k, v in owners.items() if v == owner)) in deck}


def screen(decks, owners=OWNERS):
    """Nested aggregate coverage; strict size groups require matching titles'
    visible size, not a title-similarity verdict or confirmed variant identity."""
    groups = defaultdict(set)
    categories = Counter()
    price_bands = Counter()
    for gtin, deck in decks.items():
        rows = list(owner_rows(deck, owners).values())
        size_groups = defaultdict(list)
        for row in rows:
            if row["size"] is not None:
                size_groups[row["size"]].append(row)
        title_groups = Counter(r["title"] for r in rows)
        for n in (3, 4):
            if len(deck) >= n:
                groups[f"chain_{n}"].add(gtin)
            if len(rows) >= n:
                groups[f"owner_{n}"].add(gtin)
            if sum(r["availability"] == "1" for r in rows) >= n:
                groups[f"explicit_stock_owner_{n}"].add(gtin)
            if any(c >= n for c in title_groups.values()):
                groups[f"exact_normalized_title_owner_{n}"].add(gtin)
            # Require one concordant size and no conflicting size signal
            # from any selected owner, not shopping for a favorable subgroup.
            if len(size_groups) == 1 and len(consistent := next(iter(size_groups.values()))) >= n:
                groups[f"size_corroborated_owner_{n}"].add(gtin)
                if sum(r["availability"] == "1" for r in consistent) >= n:
                    groups[f"size_and_explicit_stock_owner_{n}"].add(gtin)
                if n == 3:
                    for category in sorted({r["category"] for r in consistent if r["category"]}):
                        categories[category] += 1
                    # Use median listed base price solely to characterize
                    # price support, never compare/search policy outcomes.
                    ps = sorted(r["price"] for r in consistent)
                    mid = ps[len(ps)//2]
                    band = ("under_1" if mid < 1 else "1_to_under_5" if mid < 5
                            else "5_to_under_10" if mid < 10 else "10_or_more")
                    price_bands[band] += 1
    keys = [f"{prefix}_{n}" for prefix in ("chain", "owner", "explicit_stock_owner",
             "exact_normalized_title_owner", "size_corroborated_owner",
             "size_and_explicit_stock_owner") for n in (3, 4)]
    groups = {k: groups[k] for k in keys}
    top_categories = dict(sorted(categories.items(), key=lambda item: (-item[1], item[0]))[:20])
    return groups, top_categories, dict(sorted(price_bands.items()))


def audit(paths, expected, owners=OWNERS, chains=CHAINS):
    result = {"stage": "development_only_posted_price_feasibility",
              "city": "Zagreb", "owner_mapping": owners, "days": {}}
    sets = {}
    pins = None
    for path, spec in zip(paths, expected, strict=True):
        if path.stat().st_size != spec["bytes"] or digest(path) != spec["sha256"]:
            raise ValueError(f"Archive bytes differ for {spec['date']}")
        with ZipFile(path) as z:
            if pins is None:
                pins = select_stores(z, chains)
            decks, counts, present = scan(z, pins)
        groups, categories, bands = screen(decks, owners)
        sets[spec["date"]] = groups
        result["days"][spec["date"]] = {
            **spec, "pinned_chains_present": present,
            "selected_store_counts": counts, "unique_candidate_gtins": len(decks),
            "coverage": {k: len(v) for k, v in groups.items()},
            "size_corroborated_3_plus_top_raw_category_labels_nonexclusive": categories,
            "size_corroborated_3_plus_upper_median_list_price_eur_bands": bands,
        }
    result["pinned_store_ids"] = {c: sid for c, (sid, _) in (pins or {}).items()}
    if len(sets) == 2:
        a, b = sets.values()
        result["two_date_intersection"] = {k: len(a[k] & b[k]) for k in a}
        result["two_date_union"] = {k: len(a[k] | b[k]) for k in a}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True,
                        help="JSON file with archives list, date, bytes and sha256")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("archives", nargs="+", type=Path)
    parser.add_argument("--stock-supplement", action="store_true",
                        help="Separate exploratory expansion of explicitly stocked chains")
    args = parser.parse_args()
    expected = json.loads(args.spec.read_text())["archives"]
    if args.stock_supplement:
        # Plodine ownership supported by public shareholding reporting, NTL
        # and Gavranovic are joint sourcing/ownership-linked, and Dukat is
        # Lactalis. Use same pins both days; no substitution.
        owners = {"dukat": "lactalis", "gavranovic": "ntl", "ntl": "ntl",
                  "plodine": "plodine"}
        result = audit(args.archives, expected, owners, sorted(owners))
    else:
        result = audit(args.archives, expected)
    args.output.write_text(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main()
