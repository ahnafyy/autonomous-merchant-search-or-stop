"""Offline coverage screening of receipt-pinned webshop archives.

This produces aggregates, not verified variant decks or a policy score.
Run only on the exact receipt-pinned CSVs; never export individual offers.
"""

import argparse
import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from itertools import combinations
from pathlib import Path

# title, local ID, brand, price, barcode fields, promotion, availability, category
SCHEMAS = {
    "tehno": (";", "naziv", "sifra", "marka", "maloprodajna_cijena",
              ("barkod",), "poseban_oblik_prodaje", "dostupnost", ""),
    "sokoli": (";", "Naziv robe", "Šifra robe / SKU", "Marka robe", "Maloprodajna cijena",
               ("Barkod robe", "EAN barkod robe"), "Posebni oblik prodaje", "Dostupnost", ""),
    "zola": (";", "naziv", "sifra", "marka", "trenutna_cijena",
             ("barkod",), "poseban_oblik_prodaje", "status", ""),
    "adm": (";", "Naziv", "Sifra", "Marka", "MaloprodajnaCijena",
            ("Barkod",), "PosebniOblikProdaje", "Dostupnost", ""),
    "racunala": (";", "Naziv", "Sifra", "Marka", "MaloprodajnaCijena",
                 ("Barkod", "EAN"), "PosebniOblikProdaje", "", ""),
    "centar": (";", "naziv", "sifra", "marka", "maloprodajna_cijena",
               ("barkod",), "poseban_oblik_prodaje", "dostupnost", ""),
    "bukal": (";", "naziv", "sifra", "marka", "maloprodajna_cijena",
              ("barkod",), "posebni_oblik_prodaje", "dostupnost", "kategorija"),
    "futura": (";", "NazivRobe", "SifraRobe", "MarkaRobe", "MaloprodajnaCijena",
               ("Barkod", "EANBarkod"), "PosebanOblikProdaje", "", ""),
    "komkom": (";", "naziv", "sifra", "marka", "maloprodajna_cijena",
               ("barkod",), "posebni_oblik_prodaje", "dostupnost", ""),
    "cyber": (",", "name", "product_code", "brand", "retail_price",
              ("barcode",), "special_sale", "availability", ""),
    "fibar": (",", "NAZIV PROIZVODA", "ŠIFRA PROIZVODA", "MARKA PROIZVODA",
              "MALOPRODAJNA CIJENA", ("BARKOD",),
              "MPC ZA VRIJEME POSEBNOG OBLIKA PRODAJE", "", "KATEGORIJA PROIZVODA"),
    "elipso": (";", "Naziv", "Šifra", "Marka", "Cijena",
               ("Barkod", "EAN barkod"), "Prilika", "", ""),
    "chipoteka": (";", "Naziv proizvoda", "Šifra proizvoda", "Marka", "Maloprodajna cijena",
                  ("Barkod", "EAN barkod"), "Posebni oblik prodaje", "", ""),
    "zentro": (";", "Naziv proizvoda", "Šifra proizvoda", "Marka proizvoda",
               "Maloprodajna cijena", ("Barkod",), "Posebni oblik prodaje", "Dostupnost", ""),
    "printmedia": (";", "naziv", "sifra", "marka", "maloprodajna_cijena",
                   ("barkod",), "posebni_oblik_prodaje", "dostupnost", ""),
    "mp": (";", "Naziv robe", "Šifra robe", "Marka robe", "Maloprodajna cijena EUR",
           ("Barkod", "EAN barkod"), "Posebni oblik prodaje", "", ""),
}


def canon(value):
    value = value.strip()
    if len(value) not in (8, 12, 13, 14) or not value.isascii() or not value.isdigit():
        return None
    if not int(value) or value.startswith(("2", "02")):
        return None
    if sum(int(c) * (3 if i % 2 else 1)
           for i, c in enumerate(reversed(value))) % 10:
        return None
    key = value.zfill(14)
    if key.startswith(("0000002", "020")):
        return None
    return key


def norm(value):
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", value).casefold()))


def decimal_price(value):
    try:
        v = Decimal(value.strip().replace(",", "."))
        return v if v.is_finite() and v > 0 else None
    except InvalidOperation:
        return None


def row_gtin(row, fields):
    raw = [row[f].strip() for f in fields if row[f].strip()]
    keys = {canon(v) for v in raw}
    # Reject disagreements and invalid supplied IDs even with one valid ID.
    return keys.pop() if len(keys) == 1 and None not in keys else None


def chipoteka_model_field_candidate(row):
    """Diagnostic only: barcode plus apparently non-GTIN secondary field.

    Do not override a second plausible GTIN, even with a bad checksum.
    A model-like value is not proof that the first barcode is authoritative.
    """
    second = row["EAN barkod"].strip()
    gtin_shaped = r"(?<![0-9])(?:[0-9]{14}|[0-9]{13}|[0-9]{12}|[0-9]{8})(?![0-9])"
    if not second or re.search(gtin_shaped, second):
        return None
    if not re.fullmatch(r"[A-Za-z0-9 ._+/()-]+", second):
        return None
    return canon(row["Barkod"])


def scan(path, source, *, model_field_diagnostic=False):
    if model_field_diagnostic and source != "chipoteka":
        raise ValueError("secondary-field diagnostic is source-specific")
    delimiter, title, local_id, brand, price, codes, promo, stock, category = SCHEMAS[source]
    counts = Counter()
    availability = Counter()
    candidates = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter=delimiter)
        expected = {title, local_id, brand, price, *codes, promo}
        expected.update(x for x in (stock, category) if x)
        if source == "cyber":
            expected.update(("currency", "current_price", "availability_code", "stock_status"))
        if source == "sokoli":
            expected.add("Valuta")
        if source == "zola":
            expected.add("je_usluga")
        if not expected.issubset(reader.fieldnames or []):
            raise ValueError(f"{source}: missing expected header fields")
        for row in reader:
            counts["parsed_records"] += 1
            if None in row or any(v is None for v in row.values()):
                counts["malformed_records"] += 1
                continue
            k = row_gtin(row, codes)
            if not k and model_field_diagnostic:
                k = chipoteka_model_field_candidate(row)
                if k:
                    counts["model_like_secondary_candidates_before_other_filters"] += 1
            if not k:
                counts["no_unambiguous_valid_gtin"] += 1
                continue
            counts["valid_gtin_records"] += 1
            candidates[k].append(row)
    retained = {}
    for k, rows in candidates.items():
        if len(rows) != 1:
            counts["duplicate_gtin_keys"] += 1
            counts["duplicate_gtin_rows"] += len(rows)
            continue
        row = rows[0]
        if not norm(row[title]) or not row[local_id].strip():
            counts["missing_title_or_local_id"] += 1
            continue
        if source == "sokoli" and row["Valuta"].strip() != "EUR":
            counts["inconsistent_currency"] += 1
            continue
        if source == "zola" and row["je_usluga"].strip().casefold() != "ne":
            counts["service_or_unknown"] += 1
            continue
        amount = decimal_price(row[price])
        if amount is None:
            counts["invalid_price"] += 1
            continue
        # Exclude indicated promotions. The blank convention in these
        # source schemas means no special sale is marked, not proof of
        # final checkout price or promotion eligibility.
        no_special_sale = {
            "fibar": "", "cyber": "no", "elipso": "", "chipoteka": "", "zentro": "",
        }.get(source, "ne")
        if row[promo].strip().casefold() != no_special_sale:
            counts["promotional_or_ambiguous"] += 1
            continue
        if source == "cyber" and (
            row["currency"] != "EUR" or decimal_price(row["current_price"]) != amount
        ):
            counts["inconsistent_currency_or_current_price"] += 1
            continue
        status = row[stock].strip().casefold() if stock else ""
        availability[status or "unknown"] += 1
        if status == "nedostupno" or (source == "zentro" and status == "nije dostupno"):
            counts["explicit_unavailable"] += 1
            continue
        available = status == "dostupno"
        if source == "cyber" and available:
            if row["availability_code"].strip() != "available":
                counts["conflicting_stock_code"] += 1
                available = False
            if row["stock_status"].strip().casefold() == "na upit":
                counts["available_label_but_on_request"] += 1
        counts["available_label" if available else "availability_unknown"] += 1
        retained[k] = {
            "title": norm(row[title]),
            "brand": norm(row[brand]),
            "price": amount,
            "available_label": available,
            "stock_unambiguous": available and not (
                source == "cyber" and row["stock_status"].strip().casefold() == "na upit"
            ),
            "category": row[category].strip() if category else "",
        }
    counts["candidate_gtins"] = len(retained)
    return retained, dict(sorted(counts.items())), dict(sorted(availability.items()))


def overlaps(data, names):
    by_key = defaultdict(dict)
    for name in names:
        for k, row in data[name].items():
            by_key[k][name] = row
    stats = Counter()
    bands = Counter()
    for deck in by_key.values():
        rows = list(deck.values())
        titles = Counter(row["title"] for row in rows)
        brands = {row["brand"] for row in rows if row["brand"]}
        for n in (2, 3, 4):
            if len(rows) >= n:
                stats[f"posted_{n}_plus"] += 1
                if len(brands) == 1 and sum(bool(r["brand"]) for r in rows) >= n:
                    stats[f"brand_corroborated_{n}_plus"] += 1
                if max(titles.values()) >= n:
                    stats[f"exact_title_{n}_plus"] += 1
                if sum(r["available_label"] for r in rows) >= n:
                    stats[f"available_label_{n}_plus"] += 1
                if sum(r["stock_unambiguous"] for r in rows) >= n:
                    stats[f"nonconflicting_stock_label_{n}_plus"] += 1
        if len(rows) >= 3:
            p = sorted(row["price"] for row in rows)[len(rows) // 2]
            band = ("under_25" if p < 25 else "25_to_under_100" if p < 100
                    else "100_to_under_500" if p < 500 else "500_or_more")
            bands[band] += 1
    for n in (2, 3, 4):
        for prefix in ("posted", "brand_corroborated", "exact_title",
                       "available_label", "nonconflicting_stock_label"):
            stats.setdefault(f"{prefix}_{n}_plus", 0)
    return dict(sorted(stats.items())), dict(sorted(bands.items()))


def direct_stock_summary(data, names):
    """Aggregate full, nonconflicting stock intersection; no individual offers."""
    if len(names) < 3 or len(set(names)) != len(names) or set(names) - set(data):
        raise ValueError("invalid declared stock-source subset")
    common = set.intersection(*(set(data[n]) for n in names))
    common = {
        k for k in common if all(data[n][k]["stock_unambiguous"] for n in names)
    }
    pair_titles = {
        f"{a}__{b}": sum(data[a][k]["title"] == data[b][k]["title"] for k in common)
        for a, b in combinations(sorted(names), 2)
    }
    stats, bands = overlaps(
        {n: {k: data[n][k] for k in common} for n in names}, names
    )
    return {
        "labels": sorted(names),
        "fully_intersecting_stock_label_gtins": len(common),
        "counts": stats,
        "upper_median_eur_bands": bands,
        "pair_exact_normalized_title_counts": pair_titles,
        "missing_brand_counts": {
            n: sum(not data[n][k]["brand"] for k in common) for n in sorted(names)
        },
        "brand_counts_by_source": {
            n: dict(sorted(Counter(data[n][k]["brand"] or "unknown" for k in common).items()))
            for n in sorted(names)
        },
    }


def stock_dependence(data, pair):
    """Descriptive sensitivity to shared feeds, without inferring common ownership."""
    if len(pair) != 2 or len(set(pair)) != 2 or not set(pair) <= data.keys():
        raise ValueError("expected two distinct observed sources")
    decks = defaultdict(dict)
    for name, rows in data.items():
        for key, row in rows.items():
            if row["stock_unambiguous"]:
                decks[key][name] = row["title"]
    covered = [d for d in decks.values() if len(d) >= 3]
    both = [d for d in covered if set(pair) <= d.keys()]
    return {
        "observed_source_combinations": dict(sorted(Counter(
            "+".join(sorted(d)) for d in covered
        ).items())),
        "stock_labels_per_gtin": dict(sorted(Counter(len(d) for d in covered).items())),
        "pair": sorted(pair),
        "pair_present": len(both),
        "pair_same_normalized_title": sum(d[pair[0]] == d[pair[1]] for d in both),
        "clusters_if_pair_collapsed": dict(sorted(Counter(
            len(d) - int(set(pair) <= d.keys()) for d in covered
        ).items())),
        "distinct_normalized_titles": dict(sorted(Counter(
            len(set(d.values())) for d in covered
        ).items())),
    }


def ink_review(data, references):
    """Post hoc title checks only. Reference codes cannot add a missing offer."""
    result = Counter()
    for gtin, (model, colors, ml) in references.items():
        key = canon(gtin)
        if not key:
            raise ValueError("invalid diagnostic reference")
        rows = [d[key] for d in data.values() if key in d and d[key]["stock_unambiguous"]]
        if len(rows) < 4:
            continue
        result["four_plus_keys"] += 1
        result["offers"] += len(rows)
        for row in rows:
            title = row["title"]
            tokens = set(title.split())
            result["model_and_brand_in_title"] += int(
                model.lower() in tokens and "epson" in tokens
            )
            result["expected_color_present"] += int(bool(tokens.intersection(colors)))
            volumes = re.findall(r"\b([0-9]+) *ml\b", title)
            if not volumes:
                result["no_volume"] += 1
            elif set(volumes) == {str(ml)}:
                result["expected_volume"] += 1
            else:
                result["volume_conflict"] += 1
    return dict(result)


def audit(root, spec):
    data = {}
    reports = {}
    for receipt in spec["csv_receipts"]:
        source = receipt["source"]
        if not receipt["receipt"].startswith("200 ") or receipt["returncode"]:
            continue
        path = root / f"{source}.csv"
        if hashlib.sha256(path.read_bytes()).hexdigest() != receipt["sha256"]:
            raise ValueError(f"{source}: archive SHA-256 mismatch")
        data[source], counts, labels = scan(path, source)
        reports[source] = {"counts": counts, "availability_field_values": labels}
    all_stats, bands = overlaps(data, sorted(data))
    # KomKom operates a marketplace; export has no seller attribution.
    restricted_stats, restricted_bands = overlaps(data, sorted(set(data) - {"komkom"}))
    result = {
        "stage": "development_only_online_posted_price_screen",
        "date": spec["collection_plan"]["date"],
        "per_source": reports,
        "all_source_labels": all_stats,
        "all_source_labels_upper_median_eur_bands": bands,
        "excluding_unattributed_marketplace": restricted_stats,
        "excluding_unattributed_marketplace_upper_median_eur_bands": restricted_bands,
    }
    if spec.get("chipoteka_model_field_diagnostic"):
        if "chipoteka" not in data:
            raise ValueError("missing Chipoteka receipt-pinned archive")
        alternate, counts, _ = scan(
            root / "chipoteka.csv", "chipoteka", model_field_diagnostic=True
        )
        alternate_data = data | {"chipoteka": alternate}
        diagnostic, _ = overlaps(alternate_data, sorted(alternate_data))
        result["nonadmitting_chipoteka_secondary_field_diagnostic"] = {
            "counts": counts,
            "all_source_labels": diagnostic,
            "warning": ("Candidate retrieval only; model-like secondary field "
                        "is not proof of GTIN identity."),
        }
    if "exploratory_ink_references" in spec:
        result["exploratory_ink_title_cues"] = ink_review(data, spec["exploratory_ink_references"])
    if "feed_sensitivity_pair" in spec:
        result["stock_dependence_among_three_plus"] = stock_dependence(
            data, spec["feed_sensitivity_pair"]
        )
    if "direct_stock_source_subset" in spec:
        result["direct_stock_source_subset"] = direct_stock_summary(
            data, spec["direct_stock_source_subset"]
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipts", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.input, json.loads(args.receipts.read_text()))
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
