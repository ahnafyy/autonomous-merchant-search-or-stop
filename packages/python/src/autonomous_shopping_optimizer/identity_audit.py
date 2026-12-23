"""Post hoc sensitivity to identity screens and separate live feasibility counts."""

from __future__ import annotations

import gzip
import hashlib
import json
import random
import re
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import fmean, median

from autonomous_shopping_optimizer.hidden_card_study import split_panel_decks
from autonomous_shopping_optimizer.replay import seller_order
from autonomous_shopping_optimizer.ucp_pandora import build_ucp_panel_series

GENERIC = re.compile(
    r"gift\s*card|gift\s*certificate|protect(ion)?\b|shipping insurance|"
    r"donation|warranty|store credit"
)


def _title(s: str) -> str:
    return " ".join(re.findall("[a-z0-9]+", s.lower()))


def _screen(daily, metadata):
    sku = daily[0].product_id
    sellers = tuple(sorted({c.seller_id for d in daily for c in d.cards}))
    titles = [metadata[sku, d] for d in sellers]
    labels = {_title(t) for ts in titles for t in ts}
    generic = any(GENERIC.search(t) for t in labels)
    same = all(len(ts) == 1 for ts in titles) and len(labels) == 1 and "" not in labels
    disjoint = False
    for deck in daily:
        names = [metadata[sku, c.seller_id] for c in deck.cards]
        sets = [set(_title(next(iter(ts))).split()) for ts in names if len(ts) == 1]
        if any(a and b and a.isdisjoint(b) for a, b in combinations(sets, 2)):
            disjoint = True
    return sellers, disjoint, same and not generic


def _gap(deck, cfg):
    price = {c.seller_id: c.price_minor / 100 for c in deck.cards}
    if not 3 <= len(price) <= cfg["maximum_reveals"]:
        raise ValueError("fixed versus exhaustive requires an uncensored deck of at least three")
    orders = (
        seller_order(deck, seed=cfg["random_seed"], replicate=i)
        for i in range(cfg["permutations_per_product"])
    )
    two = fmean(min(price[o[0]], price[o[1]]) for o in orders)
    exact = fmean(min(a, b) for a, b in combinations(price.values(), 2))
    low = min(price.values())
    return two - low, len(price) - 2, exact - low, low


def _ratio(records, cfg):
    gains, extra, exact, low = zip(*records, strict=True)
    n = len(gains)
    rng = random.Random(cfg["seed"])
    ratios = []
    for _ in range(cfg["resamples"]):
        sample = rng.choices(records, k=n)
        ratios.append(sum(x[0] for x in sample) / sum(x[1] for x in sample))
    ratios.sort()
    return {
        "n": n,
        "fee": sum(gains) / sum(extra),
        "exact": sum(exact) / sum(extra),
        "low": ratios[int(0.025 * len(ratios))],
        "high": ratios[int(0.975 * len(ratios))],
        "raw_two": fmean(gains) + fmean(low),
        "raw_all": fmean(low),
        "extra": fmean(extra),
    }


def pilot_summary(folder: Path, records: str) -> dict:
    summary = json.loads((folder / "summary.json").read_text())
    raw = (folder / records).read_bytes()
    if hashlib.sha256(raw).hexdigest() != summary["records_sha256"]:
        raise ValueError("pilot measurement digest mismatch")
    rows = json.loads(raw)
    calls = summary.get("calls") or list(summary["domains"].values())
    ok = [c for c in calls if c["status"] == "ok"]
    if len(rows) != sum(c["variants"] for c in ok):
        raise ValueError("pilot accounting mismatch")
    counts = Counter(r["isbn"] for r in rows if r.get("candidate"))
    if counts and dict(counts) != summary["candidates_by_isbn"]:
        raise ValueError("candidate counts differ")
    return {
        "calls": len(calls),
        "success": len(ok),
        "variants": len(rows),
        "median_ms": median(c["search_request_ms"] for c in ok),
        "with_binding": sum(
            r.get("candidate", False) and r["flags"]["binding_agrees"] for r in rows
        ),
        "counts": dict(counts),
        "explicit_codes": sum(c["explicit_codes"] for c in ok),
        "refusals": len(summary["refusals"]),
    }


def audit(root: Path) -> dict:
    data = root / "data" / "ucp"
    cfg = json.loads((root / "research" / "hidden-card-analysis.json").read_text())
    plan = json.loads((root / "research" / "track-a.json").read_text())
    panels, _ = build_ucp_panel_series(data, cfg["ucp_pandora_observation_dates"])
    _, test = split_panel_decks(
        panels, seed=cfg["random_seed"], calibration_fraction=cfg["calibration_fraction"]
    )
    titles = defaultdict(set)
    by_sku = defaultdict(list)
    for deck in test:
        by_sku[deck.product_id].append(deck)
    with gzip.open(data / plan["audit"]["metadata"], "rt", encoding="utf8") as f:
        for line in f:
            r = json.loads(line)
            if r["sku"] in by_sku:
                titles[r["sku"], r["domain"]].add(r.get("title") or "")
    screens = {"all": [], "no_disjoint": [], "exact_title": []}
    repeats = Counter()
    for daily in by_sku.values():
        sellers, flag, strict = _screen(daily, titles)
        avg = tuple(map(fmean, zip(*(_gap(d, cfg) for d in daily), strict=True)))
        screens["all"].append(avg)
        if not flag:
            screens["no_disjoint"].append(avg)
        if strict:
            repeats[sellers] += 1
            screens["exact_title"].append(avg)
    base = root / "data" / "pilots"
    return {
        "screens": {k: _ratio(v, plan["audit"]) for k, v in screens.items()},
        "flagged": len(by_sku) - len(screens["no_disjoint"]),
        "most_common_strict_seller_set": max(repeats.values()),
        "title_pilot": pilot_summary(base / "books-01", "measurements.json"),
        "edition_pilot": pilot_summary(base / "books-02", "editions.json"),
    }
