"""Price-blind edition screening. No automatic product approvals."""

from __future__ import annotations

import hashlib
import html
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

from autonomous_shopping_optimizer.variant_evidence import clean, digest, fingerprint, text

BINDINGS = {"paperback": r"\b(paperback|softcover)\b", "hardcover": r"\b(hardcover|hardback)\b"}
PURPOSE = "identity_signal_feasibility_only"


def check_plan(plan, root=Path("research/pilots")):
    if plan["purpose"] != PURPOSE or not re.fullmatch(r"books-\d{2}", plan["id"]):
        raise ValueError("unknown pilot purpose or ID")
    old = set()
    for file in root.glob("books-*.json"):
        if file.stem == plan["id"]:
            continue
        other = json.loads(file.read_text())
        old.update(item["isbn"] for item in other.get("editions", []))
    references = Path(__file__).resolve().parents[1] / "research/edition-references.json"
    anchors = json.loads(references.read_text())["editions"]
    for e in plan["editions"]:
        ref = urlsplit(e["publisher"])
        if not clean(e.get("author")) or e["isbn"] in old:
            raise ValueError("missing author or previously attempted edition")
        # Bind the two additional publishers to the checked print editions only.
        # A publisher page may also list an ebook with another identifier.
        if any(
            e["isbn"] == anchor["isbn"] or e["publisher"] == anchor["publisher"]
            for anchor in anchors
        ):
            if e not in anchors:
                raise ValueError("edition differs from the pinned reference")
            continue
        if ref.scheme != "https" or ref.netloc not in {
            "www.penguinrandomhouse.com",
            "www.simonandschuster.com",
        }:
            raise ValueError("unrecognized reference")


def _listing(product, domain):
    source = text(product.get("url"))
    try:
        link = urlsplit(source)
    except ValueError:
        return None
    hosts = {domain, "www." + domain}
    if link.scheme != "https" or link.netloc not in hosts:
        return None
    if not re.fullmatch(r"/products/[a-zA-Z0-9_-]{1,250}/?", link.path):
        return None
    return f"https://{link.netloc}{link.path}"


def _description(item):
    value = item.get("description")
    if isinstance(value, dict):
        value = next(
            (text(value.get(k)) for k in ("plain", "markdown", "html") if text(value.get(k))), ""
        )
    return clean(html.unescape(re.sub("<[^>]*>", " ", text(value))))


def annotate(product, row, edition):
    """Evaluate facts in memory. Do not export descriptions, raw IDs or URL parameters."""
    variants = [
        v
        for v in product["variants"]
        if isinstance(v, dict) and text(v.get("id")) == row["variant_id"]
    ]
    variant = variants[0] if len(variants) == 1 else {}
    desc = " ".join(filter(None, [_description(product), _description(variant)]))
    details = " ".join(clean(row[k]) for k in ("title", "variant_title", "brand"))
    options = clean(str(row["options"]))
    all_text = " ".join((details, options, desc))
    description_ids = set(re.findall(r"(?<!\d)97[89][0-9]{10}(?!\d)", desc))
    bindings = {key for key, pattern in BINDINGS.items() if re.search(pattern, desc)}
    pack = row.get("pack")
    return {
        "listing": _listing(variant, row["domain"]) or _listing(product, row["domain"]),
        "barcode_array_present": row.get("barcode_array_present", False),
        "ambiguous_variant_id": len(variants) != 1,
        "attribute_sources": row.get("attribute_sources", []),
        "condition_reported": bool(row["condition"]),
        "variant_description_present": bool(_description(variant)),
        "only_variant_in_result": len(product["variants"]) == 1,
        "author_in_metadata": clean(edition["author"]) in all_text,
        "description_present": bool(desc),
        "description_has_isbn": edition["isbn"] in description_ids,
        "additional_isbn": bool(description_ids - {edition["isbn"]}),
        "description_has_binding": edition["format"] in bindings,
        "other_binding_in_description": bool(bindings - {edition["format"]}),
        "format_or_condition_warning": bool(
            re.search(
                r"\b(pre[- ]?owned|second[- ]hand|damaged|remainder copy|used copy|like[- ]new|"
                r"boxed set|large print|signed edition|multiple copies|audiobook|e[- ]?book)\b",
                all_text,
            )
        ),
        # Keep a seller's title label distinct from a structured variant condition.
        "new_in_title_label": any(
            bool(re.search(r"[,–—-]\s*new(?:\s+condition)?\s*$", clean(value)))
            for value in (row["title"], row["variant_title"])
        ),
        "explicit_new": row["condition"] == "new",
        "explicit_single": type(pack) is int and pack == 1,
        "other_pack": pack is not None and not (type(pack) is int and pack == 1),
        "option_count": len(row["options"]) if row["options"] is not None else None,
    }


def comparison(row):
    """Keep equality information for independent checks without copying merchant text."""
    return {
        "version": 1,
        "variant_token": digest([row["domain"], row["variant_id"]]),
        "options": digest(row["options"]),
        "sale_basis": digest(row["sale_basis"]),
        "brand": digest(clean(row["brand"])) if row["brand"] else "",
        "model": digest(clean(row["model"])) if row["model"] else "",
        "gtin": row["gtin"],
        "identifiers_ok": not row["identifier_conflict"],
        "options_valid": row["options"] is not None,
        "condition_ok": row["condition"] in ("", "new"),
        "unit_ok": row["sale_basis"] in ("each", {"unit": "each"}),
    }


def split(row, edition, screened):
    """The packet ID binds eligibility-independent attributes, never price or availability."""
    facts = row["facts"]
    identity = {
        "isbn": edition["isbn"],
        "domain": row["domain"],
        "publisher": edition["publisher"],
        "fingerprint": fingerprint(row),
        "flags": screened["flags"],
        "facts": facts,
        "comparison": comparison(row),
    }
    token = digest(identity)
    # The price-blind side contains no analyst-assigned inclusion decision.
    quote = {
        "packet_id": token,
        "observed_at": row["observed_at"],
        "price_minor": row["price_amount"],
        "source": row["price_source"],
        "currency": row["price_currency"],
        "available": row["available"],
        "candidate": screened["candidate"],
        "rejection": screened["rejection"],
    }
    return {"packet_id": token, **identity}, quote


def _encode(rows):
    return (json.dumps(rows, indent=2, sort_keys=True) + "\n").encode()


def write_packets(out, pairs, metrics):
    for filename, rows in [
        ("identities", [i for i, _ in pairs]),
        ("quotes", [q for _, q in pairs]),
    ]:
        raw = _encode(rows)
        metrics[filename + "_sha256"] = hashlib.sha256(raw).hexdigest()
        (out / (filename + ".json")).write_bytes(raw)


def audit(folder):
    """Check one saved batch offline without fitting a policy or reporting prices."""
    summary = json.loads((folder / "summary.json").read_text())
    if summary["purpose"] != PURPOSE:
        raise ValueError("not an identity pilot")

    def load(key):
        raw = (folder / (key + ".json")).read_bytes()
        if hashlib.sha256(raw).hexdigest() != summary[key + "_sha256"]:
            raise ValueError("bad archive digest")
        return json.loads(raw)

    identities, quotes = load("identities"), load("quotes")
    counts = Counter()
    for row, quote in zip(identities, quotes, strict=True):
        token = row.pop("packet_id")
        if digest(row) != token or token != quote["packet_id"]:
            raise ValueError("misaligned records")
        counts[row["domain"], row["isbn"]] += 1
    expected = {
        (c["domain"], c["isbn"]): c["variants"] for c in summary["calls"] if c["status"] == "ok"
    }
    if counts != Counter(expected) or len(identities) != summary["variants"]:
        raise ValueError("record counts differ")
    return {
        "calls": len(summary["calls"]),
        "explicit_codes": sum(r["flags"]["explicit_code"] for r in identities),
        "descriptions": sum(r["facts"]["description_present"] for r in identities),
        "refusals": summary["refusals"],
        "rows": len(identities),
        "candidates": sum(q["candidate"] for q in quotes),
        "binding_in_title_or_option": sum(r["flags"]["binding_agrees"] for r in identities),
        "binding_in_description": sum(r["facts"]["description_has_binding"] for r in identities),
        "links": sum(bool(r["facts"]["listing"]) for r in identities),
        "explicit_new": sum(r["facts"]["explicit_new"] for r in identities),
        "explicit_single": sum(r["facts"]["explicit_single"] for r in identities),
    }


def review_queue(packets):
    """Produce a price-free queue. A documented decision is still required for every item."""
    queue = {}
    for packet in packets:
        token = packet["packet_id"]
        if token in queue or digest({k: v for k, v in packet.items() if k != "packet_id"}) != token:
            raise ValueError("duplicate or altered packet")
        flags, facts = packet["flags"], packet["facts"]
        needs = ["company", "options"]
        conflict = (
            flags["conflicting_binding"]
            or flags["other_edition"]
            or facts["other_binding_in_description"]
            or facts["additional_isbn"]
            or facts["other_pack"]
            or packet.get("comparison", {}).get("condition_ok") is False
            or facts["format_or_condition_warning"]
            or facts.get("ambiguous_variant_id", True)
        )
        if not facts["explicit_new"]:
            needs.append("condition")
        if not facts["explicit_single"]:
            needs.append("quantity")
        if not flags["binding_agrees"] and not facts["description_has_binding"]:
            needs.append("binding")
        if not facts["author_in_metadata"]:
            needs.append("author")
        if not (flags["explicit_code"] or facts["description_has_isbn"]):
            needs.append("independent_identifier")
        if not flags["title_agrees"] or not (flags["explicit_code"] or flags["sku_equals_isbn"]):
            conflict = True
        queue[token] = {
            "domain": packet["domain"],
            "edition": packet["isbn"],
            "listing": facts["listing"],
            "publisher": packet["publisher"],
            "status": "conflicting_or_missing_metadata" if conflict else "needs_evidence",
            "check": needs,
        }
    return queue
