"""Test publisher-anchored edition retrieval. Never admit a match automatically."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import urllib.error
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from urllib.parse import urlsplit

from autonomous_shopping_optimizer.variant_evidence import clean, fingerprint, gtin, reject

from scripts import review_packets
from scripts.catalog_pilot import (
    COLLECTION_HOLD,
    REFUSAL_CODES,
    CatalogRefusal,
    CollectionOnHold,
    collect,
    preflight,
)
from scripts.review_packets import BINDINGS


def title_key(value):
    """Collapse apostrophe typography while retaining edition words and digits."""
    return clean(value).replace("’", "'")


def screen(row, edition):
    """A hint backed by a reference, subject to independent edition and seller review."""
    title = title_key(row["title"])
    details = " ".join([title, clean(row["variant_title"]), clean(str(row["options"]))])
    isbn = edition["isbn"]
    flags = {
        "sku_equals_isbn": row["merchant_sku"] == isbn,
        "explicit_code": row["gtin"] == gtin(isbn),
        "title_agrees": bool(
            re.search(r"\b" + re.escape(title_key(edition["title"])) + r"\b", title)
        ),
        "binding_agrees": bool(re.search(BINDINGS[edition["format"]], details)),
        "conflicting_binding": any(
            re.search(pattern, details)
            for key, pattern in BINDINGS.items()
            if key != edition["format"]
        ),
        "other_edition": bool(
            re.search(
                r"\b(workbook|used|signed|bundle|summary|abridged|audiobook|ebook|box set|"
                r"graphic novel|large print|boxed|study guide|damaged|preowned)\b",
                details,
            )
        ),
    }
    valid = (
        not reject(row)
        and (flags["sku_equals_isbn"] or flags["explicit_code"])
        and (not row["gtin"] or flags["explicit_code"])
        and flags["title_agrees"]
        and not flags["conflicting_binding"]
        and not flags["other_edition"]
    )
    return {
        "isbn": isbn,
        "domain": row["domain"],
        "at": row["observed_at"],
        "flags": flags,
        "candidate": bool(valid),
        "fingerprint": fingerprint(row),
        "price_minor": row["price_amount"],
        "currency": row["price_currency"],
        "available": row["available"],
        "rejection": reject(row),
    }


def validate(plan):
    targets = preflight(plan)
    editions = plan["editions"]
    if len(editions) != len({e["isbn"] for e in editions}):
        raise ValueError("duplicate editions")
    if not 1 <= len(editions) <= 6 or any(
        not (
            len(e["isbn"]) == 13
            and e["isbn"].startswith(("978", "979"))
            and gtin(e["isbn"])
            and e["format"] in BINDINGS
            and e["title"]
            and e["publisher"].startswith("https://")
        )
        for e in editions
    ):
        raise ValueError("invalid edition plan")
    if plan.get("purpose"):
        review_packets.check_plan(plan)
    return targets


def run(plan, out):
    targets = validate(plan)
    editions = plan["editions"]
    separate = plan.get("purpose") == review_packets.PURPOSE
    pairs = []
    out.mkdir(parents=True, exist_ok=False)
    start = datetime.now(UTC).isoformat()
    metrics = {
        "started": start,
        "purpose": plan.get("purpose", "edition_feasibility_only"),
        "plan": plan,
        "calls": [],
        "refusals": [],
        "billing_usd": None,
    }
    rows = []
    for domain, pin in targets.items():
        for idx, edition in enumerate(editions):
            if idx:
                time.sleep(2.1)
            record = {"domain": domain, "isbn": edition["isbn"]}
            try:
                describe = partial(review_packets.annotate, edition=edition) if separate else None
                offers, status = collect(domain, pin, edition["isbn"], describe=describe)
                candidates = [screen(r, edition) for r in offers]
                if sum(c["candidate"] for c in candidates) > 1:
                    for c in candidates:
                        c.update(candidate=False, rejection="ambiguous_results")
                if separate:
                    result_pairs = [
                        review_packets.split(row, edition, c)
                        for row, c in zip(offers, candidates, strict=True)
                    ]
                    pairs.extend(result_pairs)
                rows.extend(candidates)
                record.update(status, candidates=sum(c["candidate"] for c in candidates))
            except CollectionOnHold:
                raise
            except CatalogRefusal:
                metrics["refusals"].extend([domain, urlsplit(pin).hostname])
                record["status"] = "catalog_refusal"
            except urllib.error.HTTPError as exc:
                if exc.code in REFUSAL_CODES:
                    metrics["refusals"].extend([domain, urlsplit(pin).hostname])
                record["status"] = f"http_{exc.code}"
            except Exception as exc:
                record["status"] = type(exc).__name__
            metrics["calls"].append(record)
            (out / "progress.json").write_text(json.dumps(metrics, indent=2) + "\n")
            if record["status"] != "ok":
                break
    metrics["candidates_by_isbn"] = {
        e["isbn"]: sum(r["candidate"] and r["isbn"] == e["isbn"] for r in rows) for e in editions
    }
    metrics["variants"] = len(rows)
    metrics["finished"] = datetime.now(UTC).isoformat()
    if separate:
        review_packets.write_packets(out, pairs, metrics)
    else:
        payload = json.dumps(rows, indent=2, sort_keys=True) + "\n"
        metrics["records_sha256"] = hashlib.sha256(payload.encode()).hexdigest()
        (out / "editions.json").write_text(payload)
    (out / "summary.json").write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps({k: v for k, v in metrics.items() if k not in ("calls", "plan")}))
    if separate:
        print(json.dumps(review_packets.audit(out)))
    return int(not rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if args.live and COLLECTION_HOLD:
        parser.error(COLLECTION_HOLD)
    plan = json.loads(args.plan.read_text())
    validate(plan)
    if args.live:
        raise SystemExit(run(plan, Path("pilot-output")))
