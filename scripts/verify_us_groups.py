"""Historical product identity audit. Price does not determine membership."""

import csv
import json
import random
import sqlite3
from collections import defaultdict
from decimal import Decimal
from itertools import accumulate, combinations, permutations
from math import factorial
from pathlib import Path
from statistics import fmean, median

from scripts.audit_pricelists_release import ALIASES, archive, gtin, offer
from scripts.us_identity import ROOT, classify, compatible, normalize, rows, sample, valid
from scripts.us_wait_replay import depth, fit, prepare


def extract(root):
    db = sqlite3.connect("")
    db.execute("create table q(pid text, day text, owner text, amount integer, id text)")

    def each():
        for r in archive(root, "offers"):
            _, v = offer(r)
            if v:
                key, pid, m, day = v
                yield (
                    pid,
                    day,
                    ALIASES.get(m, m),
                    int((Decimal(str(r["price"])) * 100).quantize(Decimal(1))),
                    key,
                )

    db.executemany("insert into q values(?,?,?,?,?)", each())
    db.execute("create index idx on q(pid,day,owner)")
    db.execute(
        "create temp table candidates as select pid,day from q "
        "group by pid,day having count(distinct owner)>=3"
    )
    groups = defaultdict(lambda: defaultdict(list))
    for pid, day, m, p, key in db.execute(
        "select * from candidates join q using(pid,day) order by id"
    ):
        groups[pid][day].append((m, p, key))
    db.close()
    out = []
    for row in archive(root, "products"):
        pid = row["product_id"]
        code = gtin(row["gtin"])
        if pid in groups and code:
            out.append([code, pid, row["name"], row["brand"], row["mpn"], groups[pid]])
    return out


def alternatives(data, root):
    wanted = {normalize(t) for _, _, t, *_ in data}
    mapping = defaultdict(set)
    for r in archive(root, "products"):
        v = gtin(r["gtin"])
        if v:
            name = normalize(r["name"] or "")
            if name in wanted:
                mapping[name].add(v)
    return {k: len(v) for k, v in mapping.items()}


# Pinned external product references in docs/us-group-replay.md
MODELS = {"CP.MA.00000845.01", "CP.EN.00000629.01"}
CODES = {
    "9798888143650",
    "9781523515271",
    "880882708917",
    "9781963183566",
    "9780735388666",
    "075678583667",
}
PRIOR = {"00746775054540", "00722510035005", "00680692102000", "00192876886878"}


def select(k, offers, titles):
    for n in range(len(offers), 2, -1):
        for members in combinations(sorted(offers), n):
            ts = [normalize(titles[k, m]) for m in members]
            if all(compatible(x, y, valid(k)) for x, y in combinations(ts, 2)):
                return members
    return ()


def historical():
    queue = {k for k, d in sample() if classify(k, d) != "unresolved"}
    if len(queue) != 95 or not queue >= CODES | MODELS:
        raise ValueError("candidate list changed")
    titles = defaultdict(set)
    siblings = defaultdict(set)
    for r in rows("panel-2026-09-02-expanded.jsonl.gz"):
        k, m, t = r["sku"], r["domain"], r.get("title") or ""
        if k in queue:
            titles[k, m].add(t)
        siblings[m, normalize(t)].add(k)
    clean = {z: next(iter(ts)) if len(ts) == 1 else "" for z, ts in titles.items()}
    cfg = json.loads((ROOT / "research/hidden-card-analysis.json").read_bytes())
    all95 = defaultdict(list)
    distinct = defaultdict(list)
    for day in cfg["ucp_pandora_observation_dates"]:
        offers = defaultdict(dict)
        for r in rows(f"panel-observations-{day}.jsonl.gz"):
            k = r.get("sku")
            if (
                k in queue
                and r["present"] is True
                and r.get("price_currency") == "USD"
                and type(r.get("price_amount")) is int
                and r["price_amount"] > 0
                and r["domain"]
            ):
                offers[k].setdefault(r["domain"], r["price_amount"])
        for k, v in offers.items():
            group = select(k, v, clean)
            if group:
                all95[k].append(tuple(v[m] for m in group))
            unique = [m for m in v if len(siblings[m, normalize(clean[k, m])]) == 1]
            group = select(k, unique, clean)
            if group:
                distinct[k].append(tuple(v[m] for m in group))
    if set(all95) != queue:
        raise ValueError("incomplete replay")
    refs = json.loads((ROOT / "research/us-product-references.json").read_bytes())
    if set(refs) != set(distinct):
        raise ValueError("recheck product references")
    return dict(
        ucp_reference_checked={k: distinct[k] for k, r in refs.items() if not r["hold"]},
        ucp_queue=all95,
        ucp_unique_title=distinct,
        ucp_barcode={k: all95[k] for k in sorted(CODES)},
        ucp_external={k: all95[k] for k in sorted(CODES | MODELS)},
        ucp_external_no_preorders={
            k: all95[k]
            for k in sorted(CODES | MODELS)
            if not any("pre-order" in t.lower() for (code, m), t in clean.items() if code == k)
        },
    )


def published(data, counts):
    out = defaultdict(list)
    one = defaultdict(list)
    refs = defaultdict(list)
    for k, _pid, t, _, _, days in data:
        for group in days.values():
            if gtin(k) != k or not normalize(t):
                raise ValueError("archive identity changed")
            prices = {}
            for m, p, _i in sorted(group, key=lambda row: row[2]):
                prices.setdefault(m, p)
            q = tuple(prices.values())
            if len(q) < 3:
                raise ValueError("fewer than three groups")
            out[k].append(q)
            if k in PRIOR:
                refs[k].append(q)
            if counts[normalize(t)] == 1 and len(group) == len(q):
                one[k].append(q)
    if len(out) != 4925 or len(refs) != 4:
        raise ValueError("archive differs")
    return dict(archive=out, archive_unique_title_one_offer=one, archive_external=refs)


def trajectories(panel):
    for k in sorted(panel):
        size = max(factorial(len(p)) for p in panel[k])
        for prices in panel[k]:
            scale = median(prices)
            for p in permutations(prices):
                for _ in range(size // factorial(len(p))):
                    yield k, scale, len(p), list(accumulate(p, min))


def evaluate(panel, scenarios):
    keys = sorted(panel)
    random.Random(20261230).shuffle(keys)
    folds = min(5, len(keys))
    if folds < 2:
        raise ValueError("need multiple products")
    allpaths = list(trajectories(panel))
    result = defaultdict(dict)
    caps = defaultdict(list)
    for i in range(folds):
        test = set(keys[i::folds])
        train = prepare([r for r in allpaths if r[0] not in test])
        held = [r for r in allpaths if r[0] in test]
        for name, s in scenarios.items():
            delta = s.get("incremental_cents", [252.275] * 14)
            c = list(accumulate(delta, initial=0))
            par = [0] + s.get("parallel_total_cents", c[1:])
            policy, cap = fit(train, c)
            caps[name].append(cap)
            by = defaultdict(list)
            for k, _, n, p in held:
                j = depth(p, policy)
                f = min(cap, n)
                total = p[j - 1] + c[j]
                by[k].append(
                    (
                        total,
                        p[f - 1] + c[f],
                        p[-1] + c[n],
                        p[1] + c[2],
                        p[0] + c[1],
                        p[-1] + par[n],
                        j,
                        n,
                        j < n,
                        p[1] - p[-1],
                    )
                )
            for k, values in by.items():
                result[name][k] = tuple(map(fmean, zip(*values, strict=True)))
    summary = {}
    for name, vs in result.items():
        labels = [
            "adaptive",
            "cap",
            "all",
            "two",
            "first",
            "parallel_all",
            "calls",
            "available",
            "stop_share",
            "gross_after_two",
        ]
        vals = list(zip(*(vs[k] for k in keys), strict=True))
        row = {metric: round(fmean(v), 7) for metric, v in zip(labels, vals, strict=True)}
        row["caps"] = caps[name]
        for idx, label in [(1, "cap"), (2, "all"), (3, "two"), (5, "parallel_all")]:
            diffs = [b - a for a, b in zip(vals[0], vals[idx], strict=True)]
            row[label + "_minus_adaptive"] = round(fmean(diffs), 7)
            row[label + "_minus_adaptive_without_best"] = round(
                (sum(diffs) - max(diffs)) / (len(diffs) - 1), 7
            )
        net = [x - y for x, y in zip(vals[3], vals[2], strict=True)]
        row["two_minus_all_median"] = round(median(net), 7)
        row["two_minus_all"] = round(fmean(net), 7)
        row["two_minus_all_without_largest"] = round((sum(net) - max(net)) / (len(net) - 1), 7)
        row["two_minus_all_drop_top_pct"] = round(
            fmean(sorted(net)[: len(net) - max(1, len(net) // 100)]), 7
        )
        row["all_wins"] = sum(x > 0 for x in net)
        summary[name] = row

    def pair_gap(prices):
        n = len(prices)
        return 2 * sum(v * (n - i - 1) for i, v in enumerate(sorted(prices))) / (n * (n - 1)) - min(
            prices
        )

    expected = fmean(fmean(pair_gap(p) for p in days) for days in panel.values())
    if any(abs(s["gross_after_two"] - expected) > 1e-6 for s in summary.values()):
        raise ValueError("pair formula failed")
    return dict(
        products=len(keys),
        days=sum(map(len, panel.values())),
        paths=sum(factorial(len(p)) for days in panel.values() for p in days),
        with_possible_savings_after_two=sum(
            any(sorted(p)[0] < sorted(p)[-2] for p in days) for days in panel.values()
        ),
        scenarios=summary,
    )


def run(data, counts):
    scenarios = json.loads((ROOT / "research/us-wait-replay.json").read_bytes())["scenarios"]
    panels = historical() | published(data, counts)
    return dict(
        units="USD cents for money. Exploratory only. Pricelists.org 2026-11.2 CC BY 4.0.",
        unique_archive_names=sum(counts[normalize(r[2])] == 1 for r in data),
        panels={k: evaluate(v, scenarios) for k, v in panels.items()},
    )


def write_table(report, stream):
    writer = None
    for key, panel in sorted(report["panels"].items()):
        for label, result in sorted(panel["scenarios"].items()):
            record = dict(
                panel=key,
                scenario=label,
                products=panel["products"],
                product_days=panel["days"],
                orders=panel["paths"],
                possible_gain=panel["with_possible_savings_after_two"],
                **result,
            )
            if writer is None:
                writer = csv.DictWriter(stream, fieldnames=sorted(record), lineterminator="\n")
                writer.writeheader()
            writer.writerow(record)


if __name__ == "__main__":
    import sys

    folder = Path(sys.argv[1])
    data = extract(folder)
    write_table(run(data, alternatives(data, folder)), sys.stdout)
