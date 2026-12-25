"""Version 2 catalog observations. A merchant SKU never identifies a product globally."""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping

GENERIC = re.compile(
    r"\b(gift\s*(cards?|certificates?)|store credit|donation|shipping protection|"
    r"shipping insurance|package protection|order protection|extended warranty)\b"
)


def text(value: object) -> str:
    return value.strip() if isinstance(value, str) else ""


def clean(value: object) -> str:
    return " ".join(unicodedata.normalize("NFKC", text(value)).casefold().split())


# Common contracting operator in each storefront's terms of sale, checked
# 2026-12-25. See docs/track-a-status.md. This is a veto, never a positive
# ownership determination for storefronts absent from the list.
COMMON_OPERATORS = {
    "islandrecords.com": "umg-commercial-services",
    "shop.udiscovermusic.com": "umg-commercial-services",
    "store.sabrinacarpenter.com": "umg-commercial-services",
    "store.oliviarodrigo.com": "umg-commercial-services",
}


def operator_key(domain: str) -> tuple[str, str]:
    name = clean(domain).rstrip(".").removeprefix("www.")
    if name in COMMON_OPERATORS:
        return ("operator", COMMON_OPERATORS[name])
    return ("domain", name)


def gtin(value: object) -> str:
    """Validate a string without ever dropping leading zeroes. No SKU inference."""
    digits = text(value)
    if len(digits) not in (8, 12, 13, 14) or not digits.isascii() or not digits.isdigit():
        return ""
    if len(set(digits)) == 1:
        return ""
    total = sum(int(x) * (3 if i % 2 else 1) for i, x in enumerate(digits[::-1]))
    return "" if total % 10 else digits.zfill(14)


def digest(values: object) -> str:
    return hashlib.sha256(json.dumps(values, sort_keys=True).encode()).hexdigest()


def _options(variant: dict) -> list[list[str]] | None:
    raw = variant.get("options", [])
    if not isinstance(raw, list):
        return None
    result = {}
    for item in raw:
        if not isinstance(item, dict):
            return None
        name = clean(item.get("name"))
        value = clean(item.get("label", item.get("value")))
        if not name or not value or name in result:
            return None
        result[name] = value
    return [[k, v] for k, v in sorted(result.items())]


def _codes(variant: dict) -> tuple[str, bool]:
    """Validate *every* identifier, retaining only unambiguous GTIN-compatible codes."""
    ids = [
        gtin(variant[k])
        for k in ("gtin", "barcode", "upc", "ean", "isbn13")
        if variant.get(k) not in ("", None)
    ]
    barcodes = variant.get("barcodes", [])
    if not isinstance(barcodes, list):
        return "", True
    lengths = {
        "gtin": {8, 12, 13, 14},
        "ean": {8, 13},
        "jan": {8, 13},
        "upc": {12},
        "isbn": {13},
        "isbn13": {13},
        "isbn-13": {13},
    }
    for entry in barcodes:
        if not isinstance(entry, dict):
            return "", True
        kind, value = clean(entry.get("type")), text(entry.get("value"))
        if len(value) not in lengths.get(kind, set()):
            return "", True
        if kind.startswith("isbn") and not value.startswith(("978", "979")):
            return "", True
        ids.append(gtin(value))
    code = ids[0] if ids and len(set(ids)) == 1 else ""
    return code, bool(ids and not code)


_CONDITION_KEYS = {"condition", "item_condition"}
_PACK_KEYS = {"pack_quantity", "items_per_pack"}


def _field_name(name):
    return clean(name).replace(" ", "_").replace("-", "_")


def _reported_attributes(product, variant):
    """Explicit fields only. A selected option is different from a list of choices."""
    for level, item in (("product", product), ("variant", variant)):
        for suffix, container in (("", item), (".metadata", item.get("metadata"))):
            if not isinstance(container, dict):
                continue
            for name, value in container.items():
                key = _field_name(name)
                if key in _CONDITION_KEYS | _PACK_KEYS and value is not None:
                    yield level + suffix + "." + key, key, value
    options = variant.get("options")
    if isinstance(options, list):
        for option in options:
            if not isinstance(option, dict):
                continue
            key = _field_name(option.get("name"))
            if key in _CONDITION_KEYS | _PACK_KEYS:
                for field in ("label", "value"):
                    if field in option:
                        yield "variant.options." + key + "." + field, key, option[field]


def _attributes(product, variant):
    """Keep unknown, conflicting and affirmative evidence distinct and price-blind."""
    conditions, packs, sources = set(), set(), []
    for source, key, value in _reported_attributes(product, variant):
        sources.append(source)
        if key in _CONDITION_KEYS:
            if isinstance(value, list) and len(value) == 1:
                value = value[0]
            conditions.add(clean(value) or "unresolved")
        elif type(value) is int and value > 0:
            packs.add(value)
        elif isinstance(value, str) and re.fullmatch(r"[1-9][0-9]{0,8}", value.strip()):
            packs.add(int(value))
        else:
            packs.add("unresolved")
    condition = next(iter(conditions), "") if len(conditions) <= 1 else "unresolved"
    pack = next(iter(packs), None) if len(packs) <= 1 else "unresolved"
    return condition, pack, sorted(sources)


def _basis(variant: dict, product: dict):
    # Even a valid sale unit says nothing about copies inside the item.
    for item in (product, variant):
        if item.get("sale_basis", "each") not in ("each", {"unit": "each"}):
            return "unresolved"
        unit = item.get("quantity_unit")
        if unit is None:
            continue
        if not isinstance(unit, dict) or unit.get("unit") != "C62":
            return "unresolved"
        if any(
            type(unit.get(k, v)) is not int or unit.get(k, v) != v
            for k, v in (("scale", 0), ("increment", 1))
        ):
            return "unresolved"
    return variant.get("sale_basis", product.get("sale_basis", "each"))


def variant_rows(domain: str, products: list[dict], observed_at: str) -> list[dict]:
    """Keep missing values as missing. Price range minima belong to the parent."""
    rows = []
    for product in products:
        if not isinstance(product, dict) or not isinstance(product.get("variants"), list):
            continue
        for variant in product["variants"]:
            if not isinstance(variant, dict):
                continue
            price = variant.get("price")
            price = price if isinstance(price, dict) else {}
            available = variant.get("availability")
            if isinstance(available, dict):
                available = available.get("available")
            code, conflict = _codes(variant)
            brand = variant.get("brand") or product.get("brand")
            if isinstance(brand, dict):
                brand = brand.get("name")
            sku = text(variant.get("sku"))
            vid = text(variant.get("id"))
            amount = price.get("amount")
            currency = text(price.get("currency"))
            condition, pack, sources = _attributes(product, variant)
            row = {
                "schema_version": 2,
                "domain": domain,
                "observed_at": observed_at,
                "merchant_sku": sku,
                "product_id": text(product.get("id")),
                "variant_id": vid,
                "title": text(product.get("title")),
                "variant_title": text(variant.get("title")),
                "brand": text(brand),
                "model": text(variant.get("mpn") or variant.get("model")),
                "options": _options(variant),
                "gtin": code,
                "identifier_conflict": conflict,
                "barcode_array_present": "barcodes" in variant,
                "condition": condition,
                "pack": pack,
                "attribute_sources": sources,
                "sale_basis": _basis(variant, product),
                "available": available if type(available) is bool else None,
                "price_amount": amount if type(amount) is int and amount > 0 else None,
                "price_currency": currency,
                "price_source": "variant.price",
                "is_gtin_shaped": bool(code),
                "is_isbn_shaped": code.startswith(("0978", "0979")),
            }
            # Historical scripts use sku as a grouping key. Never expose a local code there.
            row["sku"] = (
                "gtin:" + code if code else "local:" + digest([domain, vid, sku, row["product_id"]])
            )
            rows.append(row)
    return rows


def fingerprint(row: dict) -> str:
    """A price-blind review is bound to one merchant, variant and exact metadata."""
    return digest(
        {
            k: row.get(k)
            for k in (
                "domain",
                "variant_id",
                "product_id",
                "merchant_sku",
                "title",
                "variant_title",
                "brand",
                "model",
                "options",
                "condition",
                "pack",
                "attribute_sources",
                "sale_basis",
                "gtin",
            )
        }
    )


def reject(row: dict) -> str | None:
    if row.get("schema_version") != 2 or row.get("price_source") != "variant.price":
        return "legacy_or_unattributed"
    if not all(text(row.get(k)) for k in ("domain", "variant_id", "title", "observed_at")):
        return "missing_provenance"
    if row.get("identifier_conflict") or row.get("options") is None:
        return "invalid_attributes"
    if row.get("available") is not True:
        return "unavailable_or_unknown"
    price = row.get("price_amount")
    if type(price) is not int or price <= 0 or row.get("price_currency") != "USD":
        return "missing_variant_price_or_non_usd"
    if GENERIC.search(clean(row["title"]).replace("-", " ")):
        return "generic"
    if row.get("condition") not in ("", "new"):
        return "condition"
    if row.get("pack") == "unresolved":
        return "unresolved_pack"
    if row.get("sale_basis") not in ("each", {"unit": "each"}):
        return "non_unit_or_unknown_basis"
    return None


def review_complete(review: dict, company: str, pack: object) -> bool:
    """Require the same evidence from raw and derived observations."""
    references = (
        "evidence",
        "key",
        "review_id",
        "company_evidence",
        "condition_evidence",
        "pack_evidence",
        "option_evidence",
    )
    return (
        bool(text(company))
        and review.get("decision") == "match"
        and all(text(review.get(field)) for field in references)
        and review.get("company_id") == company
        and review.get("condition") == "new"
        and type(review.get("pack")) is int
        and review["pack"] == 1
        and (pack is None or (type(pack) is int and pack == 1))
    )


def match_offers(
    rows: Iterable[dict],
    *,
    minimum: int = 3,
    reviews: Mapping[str, dict] | None = None,
    companies: Mapping[str, str] | None = None,
    require_review: bool = False,
) -> tuple[dict[str, list[dict]], Counter]:
    """Form candidate decks, or require reviewed identities and ownership for analysis.

    Reviews bind a cross-store product key and an evidence reference to a fingerprint.
    This keeps ambiguous SKU codes out even when they resemble a barcode.
    """
    if minimum < 2:
        raise ValueError("need multiple merchants")
    excluded = Counter()
    groups = defaultdict(list)
    reviews, companies = reviews or {}, companies or {}
    for row in rows:
        reason = reject(row)
        if reason:
            excluded[reason] += 1
            continue
        domain = row["domain"]
        company = text(companies.get(domain))
        review = reviews.get(fingerprint(row), {})
        code = gtin(row.get("gtin"))
        if require_review:
            if not review_complete(review, company, row.get("pack")):
                excluded["unreviewed"] += 1
                continue
            key = "review:" + text(review["key"])
            row = {**row, "condition": "new", "pack": 1}
        elif code:
            key = "gtin:" + code
        else:
            excluded["needs_identity_review"] += 1
            continue
        company = company or ".".join(domain.split(".")[-2:])
        groups[key].append({**row, "company_id": company, "sku": key})

    return resolve_groups(groups, excluded, minimum=minimum)


def resolve_groups(groups: Mapping[str, list[dict]], excluded: Counter, *, minimum: int = 3):
    """Drop whole groups for duplicate ownership or conflicting comparison attributes."""
    if minimum < 2:
        raise ValueError("need multiple merchants")
    output = {}
    for key, items in sorted(groups.items()):
        # No cheapest-row or last-row selection for duplicate stores or variants.
        if (
            len({clean(r["company_id"]) for r in items}) != len(items)
            or len({operator_key(r["domain"]) for r in items}) != len(items)
        ):
            excluded["duplicate_company_or_variant"] += len(items)
            continue
        fields = ("brand", "model", "condition", "gtin")
        conflict = any(len({clean(r[f]) for r in items if r.get(f)}) > 1 for f in fields)
        for f in ("pack", "options", "sale_basis"):
            conflict |= len({digest(r.get(f)) for r in items}) > 1
        if conflict:
            excluded["attribute_conflict"] += len(items)
        elif len(items) < minimum:
            excluded["insufficient_sellers"] += len(items)
        else:
            output[key] = sorted(items, key=lambda r: r["domain"])
    return output, excluded


def unique_rows(rows: list[dict]) -> dict[str, dict]:
    """Repeated keys are unresolved, never silently take the last quote."""
    counts = Counter(r["sku"] for r in rows)
    return {r["sku"]: r for r in rows if counts[r["sku"]] == 1}
