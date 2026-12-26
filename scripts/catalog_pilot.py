"""One bounded, read-only feasibility batch. Never train or score on these observations."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

from autonomous_shopping_optimizer.variant_evidence import (
    fingerprint,
    gtin,
    match_offers,
    operator_key,
    variant_rows,
)

DATA = Path("data/ucp")
CAP = "dev.ucp.shopping.catalog.search"
PROFILE = (
    "https://cdn.jsdelivr.net/gh/ahnafyy/autonomous-merchant-search-or-stop"
    "@main/site/public/ucp-agent-profile.json"
)
CONTACT = "https://github.com/ahnafyy/autonomous-merchant-search-or-stop"
MAX_BYTES = 4 * 1024 * 1024


REFUSAL_CODES = {401, 403, 405, 429, 451}


# All pilot pins resolve to Shopify Catalog. A capability or inventory flag
# does not grant research access. See docs/track-a-status.md, December 26.
COLLECTION_HOLD = "Shopify Catalog research collection on hold. Offline inspection only."


class CollectionOnHold(RuntimeError):
    """Local access decision, never a merchant refusal or an empty result."""


class CatalogRefusal(ValueError):
    """The service declined a request inside a successful HTTP response."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request(url, body=None):
    if COLLECTION_HOLD:
        raise CollectionOnHold(COLLECTION_HOLD)
    headers = {
        "User-Agent": f"SearchOrStop/2.0 (+{CONTACT}; read-only research)",
        "Accept": "application/json, text/event-stream",
    }
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.build_opener(NoRedirect).open(req, timeout=12) as response:
        raw = response.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("response_too_large")
        if response.headers.get_content_type() == "text/event-stream":
            raw = next(line[5:].strip() for line in raw.splitlines() if line.startswith(b"data:"))
        return json.loads(raw)


def preflight(plan, data=DATA):
    """Pin both store and transport. Never follow an endpoint supplied only at runtime."""
    inv = json.loads((data / "inventory-declared-capability-2026-08-02.json").read_text())
    allowed = {
        e["merchant_id"]
        for e in inv["endpoints"]
        if e["permission_status"] in {"declared_capability", "verified"}
        and e["read_operation"] == "search_catalog"
        and e["side_effect_free"] is True
        and e["exact_product_lookup"] is True
        and not e.get("auth_env_var")
        and e["rate_limit_per_minute"] >= 30
    }
    history = json.loads((data / "gtin-scan-2026-08-02.json").read_text())
    pins = {item["domain"]: item.get("mcp_endpoint") for item in history["domains"]}
    deny = {
        s.split("#")[0].strip().lower()
        for s in (data / "crawler-denylist.txt").read_text().splitlines()
    }
    # The fixed pause is valid only for endpoints allowing at least 30/minute.
    # Persisted pilot refusals apply even before the next denylist sync.
    for filename in ("summary.json", "progress.json"):
        for prior in (data.parent / "pilots").glob("*/" + filename):
            deny.update(s.strip().lower() for s in json.loads(prior.read_text())["refusals"])
    # Older refusal records sometimes name only the storefront. Carry those
    # decisions across its pinned transport and all aliases before any request.
    # Expand across both host and operator links, including indirect aliases.
    links = [
        (name.lower(), urlsplit(pin).hostname, operator_key(name))
        for name, pin in pins.items()
        if pin and urlsplit(pin).hostname
    ]
    blocked = {operator_key(name) for name in deny}
    while True:
        size = len(deny), len(blocked)
        for domain, host, operator in links:
            if domain in deny or host in deny or operator in blocked:
                deny.update((domain, host))
                blocked.add(operator)
        if size == (len(deny), len(blocked)):
            break
    targets = {}
    operators = set()
    if not 1 <= len(plan["domains"]) <= 10 or len(set(plan["domains"])) != len(plan["domains"]):
        raise ValueError("invalid pilot size")
    for d in plan["domains"]:
        url = pins.get(d) or ""
        host = urlsplit(url).hostname
        if (
            d not in allowed
            or not re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}", d)
            or not re.fullmatch(r"https://[a-z0-9-]+\.myshopify\.com/api/ucp/mcp", url)
            or host in deny
            or d in deny
            or url in targets.values()
            or operator_key(d) in operators
        ):
            raise ValueError(f"ineligible domain: {d}")
        operators.add(operator_key(d))
        targets[d] = url
    return targets


def parse_response(data):
    result = data.get("result") or {}
    if data.get("error") or result.get("isError"):
        # Inspect only error envelopes. Never save messages or classify product text.
        error = data.get("error") or result
        message = json.dumps(error, ensure_ascii=True).casefold()
        if re.search(
            r"\b(401|403|405|429|451|forbidden|unauthorized|unauthorised|"
            r"access denied|permission denied|too many requests|rate limit(?:ed)?|"
            r"authentication required|method not allowed|access refused)\b",
            message.replace("_", " ").replace("-", " "),
        ):
            raise CatalogRefusal("catalog refusal")
        raise ValueError("catalog error")
    parsed = result.get("structuredContent")
    if not isinstance(parsed, dict):
        parsed = json.loads(result["content"][0]["text"])
    if not isinstance(parsed.get("products"), list):
        raise ValueError("no products field")
    return parsed["products"]


def collect(domain, pin, query, *, describe=None):
    ucp = request(f"https://{domain}/.well-known/ucp")["ucp"]
    services = ucp.get("services", {}).get("dev.ucp.shopping", [])
    if not ucp.get("capabilities", {}).get(CAP):
        return [], {"status": "missing_search_capability"}
    if not any(s.get("transport") == "mcp" and s.get("endpoint") == pin for s in services):
        return [], {"status": "changed_transport"}
    payload = {
        "jsonrpc": "2.0",
        "method": "tools/call",
        "id": 1,
        "params": {
            "name": "search_catalog",
            "arguments": {
                "meta": {"ucp-agent": {"profile": PROFILE}},
                "catalog": {"query": query, "pagination": {"limit": 10}},
            },
        },
    }
    time.sleep(2.1)
    start = time.monotonic_ns()
    response = request(pin, json.dumps(payload).encode())
    latency = round((time.monotonic_ns() - start) / 1e6, 2)
    stamp = datetime.now(UTC).isoformat()
    items = parse_response(response)
    rows = []
    for item in items:
        for row in variant_rows(domain, [item], stamp):
            if describe is not None:
                row["facts"] = describe(item, row)
            rows.append(row)
    return rows, {
        "status": "ok",
        "observed_at": stamp,
        "search_request_ms": latency,
        "products": len(items),
        "variants": len(rows),
        "priced_usd": sum(
            r["price_currency"] == "USD" and r["price_amount"] is not None for r in rows
        ),
        "explicit_codes": sum(bool(r["gtin"]) for r in rows),
        "sku_checksum_hints": sum(bool(gtin(r["merchant_sku"])) for r in rows),
    }


def run(plan, targets, out):
    out.mkdir(parents=True, exist_ok=False)
    metrics = {
        "purpose": "feasibility_only",
        "plan": plan,
        "started": datetime.now(UTC).isoformat(),
        "domains": {},
        "refusals": [],
        "billing_usd": None,
    }
    observations = []
    for domain, pin in targets.items():
        try:
            rows, result = collect(domain, pin, plan["query"])
            observations.extend(rows)
        except CollectionOnHold:
            raise
        except CatalogRefusal:
            result = {"status": "catalog_refusal"}
            metrics["refusals"].extend([domain, urlsplit(pin).hostname])
        except urllib.error.HTTPError as exc:
            result = {"status": f"http_{exc.code}"}
            if exc.code in REFUSAL_CODES:
                metrics["refusals"].extend([domain, urlsplit(pin).hostname])
        except Exception as exc:
            # Never publish merchant response text, headers, or credential-bearing URLs.
            result = {"status": type(exc).__name__}
        metrics["domains"][domain] = result
        (out / "progress.json").write_text(json.dumps(metrics, indent=2) + "\n")
    groups, excluded = match_offers(observations)
    metrics["candidate_groups"] = len(groups)
    metrics["exclusions"] = excluded
    metrics["variant_count"] = len(observations)
    metrics["finished"] = datetime.now(UTC).isoformat()
    # Keep only derived numeric evidence for the public pilot. No response dumps.
    records = [
        {
            "observed_at": r["observed_at"],
            "fingerprint": fingerprint(r),
            "price_minor": r["price_amount"],
            "currency": r["price_currency"],
            "available": r["available"],
            "source": r["price_source"],
        }
        for r in observations
    ]
    payload = json.dumps(records, sort_keys=True, indent=2) + "\n"
    metrics["records_sha256"] = hashlib.sha256(payload.encode()).hexdigest()
    (out / "measurements.json").write_text(payload)
    (out / "summary.json").write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps(metrics, sort_keys=True))
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("pilot-output"))
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if args.live and COLLECTION_HOLD:
        parser.error(COLLECTION_HOLD)
    plan = json.loads(args.plan.read_text())
    targets = preflight(plan)
    if not args.live:
        print(f"Historical pins for {len(targets)} domains. {COLLECTION_HOLD}")
        return 0
    return int(run(plan, targets, args.out)["variant_count"] == 0)


if __name__ == "__main__":
    raise SystemExit(main())
