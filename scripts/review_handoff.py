"""Build development-only edition comparisons after all price-blind decisions are recorded."""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

from autonomous_shopping_optimizer.replay import SellerCard, SellerDeck
from autonomous_shopping_optimizer.ucp_pandora import UcpDeckBuildResult
from autonomous_shopping_optimizer.variant_evidence import (
    gtin,
    resolve_groups,
    review_complete,
    text,
)

from scripts.review_packets import audit, review_queue


def _eligible(packet, quote, review, check, company):
    edition = packet["isbn"]
    attrs = packet["comparison"]
    if (
        check["status"] != "needs_evidence"
        or not check["listing"]
        or not all(
            attrs[f] is True for f in ("options_valid", "identifiers_ok", "condition_ok", "unit_ok")
        )
        or not gtin(edition)
        or attrs["gtin"] not in ("", gtin(edition))
    ):
        return "identity_conflict"
    if (
        not review_complete(review, company, None)
        or review.get("key") != "isbn13:" + edition
        or not all(
            text(review.get(f))
            for f in ("identifier_evidence", "author_evidence", "binding_evidence")
        )
    ):
        return "missing_evidence"
    if (
        quote["candidate"] is not True
        or quote["rejection"] is not None
        or quote["available"] is not True
        or quote["source"] != "variant.price"
        or quote["currency"] != "USD"
        or type(quote["price_minor"]) is not int
        or quote["price_minor"] <= 0
    ):
        return "ineligible_quote"
    return None


def development_decks(
    folder: Path, *, summary_sha256: str, decisions: dict, companies: dict
) -> UcpDeckBuildResult:
    """Require an external summary digest and one match, exclusion or deferral per packet.

    The digest binds the two files to one batch. It does not authenticate the evidence
    or establish that the reviewer was blind. Freeze decisions before opening quotes.
    """
    raw = (folder / "summary.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != summary_sha256:
        raise ValueError("summary digest mismatch")
    summary = json.loads(raw)
    audit(folder)
    packets = json.loads((folder / "identities.json").read_bytes())
    if any(p.get("comparison", {}).get("version") != 1 for p in packets):
        raise ValueError("legacy pilots lack comparison attributes")
    queue = review_queue(packets)
    if set(decisions) != set(queue):
        raise ValueError("record every decision on this exact packet set")
    fingerprints = {p["packet_id"]: p["fingerprint"] for p in packets}
    refs = set()
    for token, decision in decisions.items():
        ref = text(decision.get("review_id"))
        if (
            not ref
            or ref in refs
            or decision.get("decision") not in ("match", "exclude", "unresolved")
            or decision.get("fingerprint") != fingerprints[token]
        ):
            raise ValueError("decision binding or review ID invalid")
        refs.add(ref)
    by_call = {
        (c["domain"], c["isbn"]): c["observed_at"] for c in summary["calls"] if c["status"] == "ok"
    }
    if len(by_call) != sum(c["status"] == "ok" for c in summary["calls"]):
        raise ValueError("duplicate successful search")
    dates = set()
    groups, exclusions = defaultdict(list), Counter()
    quotes = json.loads((folder / "quotes.json").read_bytes())
    for packet, quote in zip(packets, quotes, strict=True):
        token, domain = packet["packet_id"], packet["domain"]
        stamp = quote["observed_at"]
        if stamp != by_call[domain, packet["isbn"]]:
            raise ValueError("quote belongs to a different observation")
        observed = datetime.fromisoformat(stamp)
        if observed.utcoffset() != UTC.utcoffset(None):
            raise ValueError("require UTC observation time")
        dates.add(observed.date().isoformat())
        decision = decisions[token]
        if decision["decision"] != "match":
            exclusions[decision["decision"]] += 1
            continue
        company = text(companies.get(domain))
        reason = _eligible(packet, quote, decision, queue[token], company)
        if reason:
            exclusions[reason] += 1
            continue
        groups[decision["key"]].append(
            {
                **packet["comparison"],
                "company_id": company,
                "domain": domain,
                "condition": "new",
                "pack": 1,
                "amount": quote["price_minor"],
            }
        )
    if len(dates) > 1:
        raise ValueError("separate UTC dates before collecting")
    accepted, exclusions = resolve_groups(groups, exclusions)
    decks = tuple(
        SellerDeck(
            deck_id=f"{key}@{next(iter(dates))}::development-v1",
            product_id=key,
            option_key=key,
            title=None,
            cards=tuple(
                SellerCard(
                    seller_id=r["domain"],
                    company_id=r["company_id"],
                    variant_id=r["variant_token"],
                    price_minor=r["amount"],
                    currency="USD",
                )
                for r in group
            ),
        )
        for key, group in accepted.items()
    )
    return UcpDeckBuildResult(decks, len(packets), dict(exclusions))
