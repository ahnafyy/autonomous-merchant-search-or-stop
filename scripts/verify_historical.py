"""Independent reconstruction from the staged study specification and historical inputs."""

import gzip
import hashlib
import json
import math
import random
import re
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, combinations
from pathlib import Path
from statistics import mean, median


def load_panel(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def fee(row):
    time = Fraction(row["time_ms"] * row["time_value_minor_per_minute"], 60000)
    api = row["shopping_api_calls"] * Fraction(
        row["shopping_api_cost_minor_numerator_per_call"],
        row["shopping_api_cost_minor_denominator_per_call"],
    )
    model = sum(
        Fraction(row[k + "_tokens"] * row[k + "_cost_minor_per_million"], 1000000)
        for k in ("input", "output")
    )
    return time + api + model


def least(margins, mask):
    """Bisect exact cumulative mass of deletable margins with the original sign."""
    s = sum(margins)
    if not s:
        return None
    order = sorted(
        (abs(x) for x, ok in zip(margins, mask, strict=True) if ok and x * s > 0), reverse=True
    )
    if sum(order) <= abs(s):
        return None
    return bisect_right(list(accumulate(order)), abs(s)) + 1


def verify_inputs(study, base):
    """Require all 10 registered dates, the reference catalog and the pilot archives."""
    settings = study["historical_settings"]
    dates = settings["ucp_pandora_observation_dates"]
    if len(dates) != len(set(dates)) or len(dates) != 10:
        raise ValueError("unexpected historical calendar")
    required = {"data/ucp/panel-observations-" + d + ".jsonl.gz" for d in dates}
    required.update(
        {
            "data/ucp/" + study["audit"]["metadata"],
            "data/ucp/global-catalog-study-2026-09-18-deep.json",
            "data/ucp/panel-observation-quality.json",
        }
    )
    pilot = study["pilot"]
    if pilot["inputs"] != [f"data/pilots/books-{i:02}" for i in range(1, 7)]:
        raise ValueError("unexpected pilot archive")
    for i, (folder, files) in enumerate(zip(pilot["inputs"], pilot["record_files"], strict=True)):
        expected_files = {0: ["measurements.json"], 1: ["editions.json"]}.get(
            i, ["identities.json", "quotes.json"]
        )
        if files != expected_files:
            raise ValueError("pilot file list differs")
        required.update(folder + "/" + name for name in ["summary.json", *files])
    if set(study["input_sha256"]) != required:
        raise ValueError("incomplete or unexpected input manifest")
    for key, expected in study["input_sha256"].items():
        if not re.fullmatch(
            r"data/(?:ucp|pilots/books-[0-9]{2})/[A-Za-z0-9_-]+\.json(?:l\.gz)?", key
        ):
            raise ValueError("unexpected input name")
        file = base / key
        with file.open("rb") as fh:
            if hashlib.file_digest(fh, "sha256").hexdigest() != expected:
                raise ValueError("source digest mismatch: " + key)
    print("input hashes", len(study["input_sha256"]))


def interval(sample, saved, mask, audit):
    """Resample whole codes, keeping the observed gap and saved calls together."""
    rng = random.Random(audit["seed"])
    pool = [(float(g) / 100, float(k)) for g, k, ok in zip(sample, saved, mask, strict=True) if ok]
    ratios = []
    for _ in range(audit["resamples"]):
        x, y = zip(*rng.choices(pool, k=len(pool)), strict=True)
        ratios.append(sum(x) / sum(y))
    ratios.sort()
    return [ratios[int(q * len(ratios))] for q in (0.025, 0.975)]


def verify_split_runs(study, base):
    """Recount recorded classifications without reclassifying merchant responses."""
    reported = study["reconstruction_checks"]["identity_audit"]["split_pilots"]
    folders = [base / path for path in study["pilot"]["inputs"][2:]]
    if {folder.name for folder in folders} != set(reported):
        raise ValueError("split pilot coverage differs")
    for folder in folders:
        summary = json.loads((folder / "summary.json").read_bytes())
        calls = summary["calls"]
        quotes = json.loads((folder / "quotes.json").read_bytes())
        ids = json.loads((folder / "identities.json").read_bytes())
        by_id = {q["packet_id"]: q for q in quotes}
        if len(by_id) != len(quotes):
            raise ValueError("duplicate outcome")
        counts = Counter()
        for row in ids:
            token = row.pop("packet_id")
            if hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest() != token:
                raise ValueError("bad identity key")
            outcome = by_id.pop(token)
            counts["variants"] += 1
            counts["candidates"] += outcome["candidate"]
            counts["with_binding"] += outcome["candidate"] and row["flags"]["binding_agrees"]
            facts = row["facts"]
            counts["new"] += facts["explicit_new"]
            counts["single"] += facts["explicit_single"]
            counts["both"] += facts["explicit_new"] and facts["explicit_single"]
        timings = [c["search_request_ms"] for c in calls if c["status"] == "ok"]
        observed = dict(
            counts,
            calls=len(calls),
            success=len(timings),
            median_ms=median(timings),
            refusals=len(summary["refusals"]),
            billing_usd=summary["billing_usd"],
        )
        if by_id or observed != reported[folder.name]:
            raise ValueError("split pilot summary differs")
        print(folder.name, len(timings), len(ids), counts["candidates"], observed["median_ms"])


def historical_rows(study, base):
    verify_inputs(study, base)
    verify_split_runs(study, base)
    settings = study["historical_settings"]
    panels = defaultdict(list)
    for d in settings["ucp_pandora_observation_dates"]:
        daily = defaultdict(dict)
        for r in load_panel(base / "data" / "ucp" / f"panel-observations-{d}.jsonl.gz"):
            if "schema_version" in r or "variant_id" in r:
                raise ValueError("historical data only")
            if r["present"] is not True or r.get("price_currency") != "USD":
                continue
            price = r.get("price_amount")
            if (
                type(price) is int
                and price > 0
                and all(isinstance(r.get(k), str) and r[k] for k in ("sku", "domain"))
            ):
                daily[r["sku"]].setdefault(r["domain"], price)
        for code, offers in daily.items():
            if len(offers) >= settings["minimum_independent_sellers"]:
                panels[code].append((d, offers))
    codes = sorted(panels)
    random.Random(settings["random_seed"]).shuffle(codes)
    held = codes[round(len(codes) * settings["calibration_fraction"]) :]
    checks = study["reconstruction_checks"]
    if (
        len(held) != checks["historical_held_out_groups"]
        or len(codes) - len(held) != checks["historical_calibration_groups"]
    ):
        raise ValueError("historical split differs")
    titles = defaultdict(set)
    target = set(held)
    for x in load_panel(base / "data" / "ucp" / study["audit"]["metadata"]):
        if x["sku"] in target:
            titles[x["sku"], x["domain"]].add(x.get("title") or "")
    flags, gains, saved, sample, low, strict = [], [], [], [], [], []
    for code in held:
        flags.append(False)
        prices = []
        title_set = set()
        exact = True
        for date, offers in panels[code]:
            terms = []
            for domain in offers:
                raw = titles[code, domain]
                if len(raw) != 1:
                    exact = False
                    continue
                label = " ".join(re.findall("[a-z0-9]+", next(iter(raw)).lower()))
                title_set.add(label)
                if label:
                    terms.append(set(label.split()))
            flags[-1] |= any(not a & b for a, b in combinations(terms, 2))
            p = sorted(offers.values())
            n = len(p)
            if n > settings["maximum_reveals"] or n < 3:
                raise ValueError("incompatible reveal horizon")
            # Sorted price i is the smaller of exactly n-i-1 pairs (break ties by rank).
            gap = Fraction(2 * sum((n - i - 1) * (v - p[0]) for i, v in enumerate(p)), n * (n - 1))
            draws = []
            for j in range(settings["permutations_per_product"]):
                order = sorted(offers)
                random.Random(f"{settings['random_seed']}:{code}@{date}::ucp-panel:{j}").shuffle(
                    order
                )
                draws.append(min(offers[order[0]], offers[order[1]]) - p[0])
            prices.append((gap, Fraction(n - 2), Fraction(sum(draws), len(draws)), Fraction(p[0])))
        for arr, vals in zip((gains, saved, sample, low), zip(*prices, strict=True), strict=True):
            arr.append(mean(vals))
        generic = (
            r"gift\s*card|gift\s*certificate|protect(ion)?\b|shipping insurance|"
            r"donation|warranty|store credit"
        )
        strict.append(
            exact
            and len(title_set) == 1
            and bool(next(iter(title_set)))
            and not re.search(generic, next(iter(title_set)))
        )

    policy = policy_inputs(settings, panels, codes[: len(codes) - len(held)], held)
    return flags, gains, saved, sample, strict, low, policy


def check_results(study, flags, gains, saved, sample, strict, low=None):
    reported = study["reconstruction_checks"]["identity_audit"]
    settings = study["historical_settings"]
    n = study["reconstruction_checks"]["historical_held_out_groups"]
    if not n or any(len(a) != n for a in (flags, gains, saved, sample, strict)):
        raise ValueError("historical group count differs")
    if sum(flags) != reported["flagged"] or len(reported["deletion"]) != 3:
        raise ValueError("flag or scenario count differs")
    tolerance = study["audit"]["tolerance_usd"]
    if not 0 < tolerance <= 1e-6:
        raise ValueError("invalid tolerance")

    def check(value, target):
        if not math.isclose(float(value), target, rel_tol=0, abs_tol=tolerance):
            raise ValueError((value, target))

    for screen, mask in (
        ("all", [True] * n),
        ("no_disjoint", [not x for x in flags]),
        ("exact_title", strict),
    ):

        def average(data, mask=mask):
            return mean(x for ok, x in zip(mask, data, strict=True) if ok)

        result = reported["screens"][screen]
        if result["n"] != sum(mask):
            raise ValueError("screen counts differ")
        check(average(gains) / average(saved) / 100, result["exact"])
        check(average(sample) / average(saved) / 100, result["fee"])
        check(average(saved), result["extra"])
        if low is not None:
            check(average(low) / 100, result["raw_all"])
            check((average(low) + average(sample)) / 100, result["raw_two"])
        lower, upper = interval(sample, saved, mask, study["audit"])
        check(lower, result["low"])
        check(upper, result["high"])
        print(screen, sum(mask), float(average(gains) / average(saved) / 100))
    for scenario, row in zip(settings["cost_scenarios"], reported["deletion"], strict=True):
        c = fee(scenario)
        check(c / 100, row["fee_usd"])
        margins = [g - c * k for g, k in zip(gains, saved, strict=True)]
        check(mean(margins) / 100, row["cap_minus_exhaustive_usd"])
        results = least(margins, [True] * n), least(margins, flags)
        if results != (row["minimum_removed"], row["minimum_flagged_removed"]):
            raise ValueError("deletion counts differ")
        print(float(c / 100), float(mean(margins) / 100), results)


def latency_rows(study, base):
    runs = []
    for path in study["pilot"]["inputs"]:
        summary = json.loads((base / path / "summary.json").read_bytes())
        if summary["billing_usd"] is not None or summary["refusals"]:
            raise ValueError("review changed pilot billing or refusal evidence")
        calls = summary.get("calls") or list(summary["domains"].values())
        if any(c["status"] != "ok" for c in calls):
            raise ValueError("audit unsuccessful calls separately")
        runs.append(sorted([c["search_request_ms"], c["variants"]] for c in calls))
    return runs


def check_timings(study, runs):
    audit = study["reconstruction_checks"]["identity_audit"]
    targets = [audit["title_pilot"], audit["edition_pilot"]]
    targets.extend(audit["split_pilots"][f"books-{i:02}"] for i in range(3, 7))
    for i, (calls, target) in enumerate(zip(runs, targets, strict=True), 1):
        ms, counts = zip(*calls, strict=True)
        if (
            any(type(t) not in (float, int) or not math.isfinite(t) or t < 0 for t in ms)
            or any(type(c) is not int or c < 0 for c in counts)
            or len(ms) != target["calls"]
            or len(ms) != target["success"]
            or sum(counts) != target["variants"]
            or median(ms) != target["median_ms"]
        ):
            raise ValueError("pilot timing or count differs")
        print("pilot", i, len(ms), sum(counts), median(ms))


def pack_ratio(value):
    # Hex avoids interpreter-specific decimal digit limits for sums of fractions.
    return [hex(value.numerator), hex(value.denominator)]


def policy_inputs(settings, panels, train, held):
    """Private sufficient statistics for fixed-order, normalized historical fits only."""
    width = settings["relative_price_bin_basis_points"]
    repeats = settings["permutations_per_product"]
    horizon = settings["maximum_reveals"]
    seed = settings["random_seed"]
    # Stop loss = incumbent / median + fee * depth / median.
    states = defaultdict(lambda: [0, Fraction(), Fraction(), Counter()])
    fixed = [[0.0, 0.0] for _ in range(horizon)]
    first = [0.0, 0.0, 0.0]
    test = []
    for training, cohort in ((True, train), (False, sorted(held))):
        for code in cohort:
            days = panels[code]
            count = repeats * len(days)
            steps = defaultdict(lambda: [0, 0, 0.0, 0.0])
            for stamp, offers in days:
                size = len(offers)
                if not 3 <= size <= horizon:
                    raise ValueError("require full historical horizon")
                inv = 1 / Fraction(median(offers.values()))
                scale = float(inv)
                # Pool positions within a day before adding exact rational sums.
                daily = defaultdict(lambda: [0, 0])
                for j in range(repeats):
                    order = sorted(offers)
                    random.Random(f"{seed}:{code}@{stamp}::ucp-panel:{j}").shuffle(order)
                    prices = list(accumulate((offers[s] for s in order), min))
                    bins = tuple(p * 10000 // prices[0] // width * width for p in prices)
                    if training:
                        for i, bucket in enumerate(bins):
                            key = (size, i + 1, bucket)
                            daily[key][0] += 1
                            daily[key][1] += prices[i]
                            if i + 1 < size:
                                states[key][3][bins[i + 1]] += 1
                        for k in range(1, horizon + 1):
                            used = min(k, size)
                            fixed[k - 1][0] += prices[used - 1] * scale / count
                            fixed[k - 1][1] += used * scale / count
                    else:
                        first[0] += prices[0] * scale / count
                        first[1] += prices[0] / count
                        first[2] += scale / count
                        for k in range(1, size):
                            change = prices[k] - prices[k - 1]
                            entry = steps[size, bins[:k]]
                            entry[0] += 1
                            entry[1] += change
                            entry[2] += change * scale
                            entry[3] += scale
                for key, (visits, total) in daily.items():
                    record = states[key]
                    record[0] += visits
                    record[1] += total * inv
                    record[2] += key[1] * visits * inv
            if not training:
                test.append([count, [[n, path, *row] for (n, path), row in sorted(steps.items())]])
    return {
        "states": [
            [*key, visits, pack_ratio(a), pack_ratio(b), sorted(edges.items())]
            for key, (visits, a, b, edges) in sorted(states.items())
        ],
        "fixed": fixed,
        "first": first,
        "test": test,
    }


def refit(inputs, cost):
    """Backward induction. All remaining sellers fit in the original reveal budget."""
    values, decisions = {}, set()
    incoming = Counter()
    for n, k, bucket, count, a, b, edges in reversed(inputs["states"]):
        key = n, k, bucket
        if key in values or count <= 0 or not 1 <= k <= n:
            raise ValueError("invalid calibration state")
        stop = (
            Fraction(*(int(x, 16) for x in a)) + cost * Fraction(*(int(x, 16) for x in b))
        ) / count
        if sum(t for _, t in edges) != (count if k < n else 0):
            raise ValueError("invalid transition count")
        values[key] = stop
        if edges:
            future = Fraction()
            for child, t in edges:
                successor = n, k + 1, child
                if t <= 0 or successor not in values:
                    raise ValueError("invalid transition")
                incoming[successor] += t
                future += values[successor] * t
            if future < count * stop:
                decisions.add(key)
                values[key] = future / count
    if any(incoming[n, k, b] != count for n, k, b, count, *_ in inputs["states"] if k > 1):
        raise ValueError("calibration flow differs")
    losses = [a + float(cost) * b for a, b in inputs["fixed"]]
    return decisions, losses.index(min(losses)) + 1


def evaluate_steps(steps, decisions, depth, cost):
    """Score each additional inspection only if the whole preceding path continues."""
    count, rows = steps
    if count <= 0 or sum(row[2] for row in rows if len(row[1]) == 1) != count:
        raise ValueError("incomplete evaluation paths")
    flow = Counter()
    seen = set()
    sums = {name: [0.0, 0.0, 0.0] for name in ("adaptive", "fixed", "search_all")}
    for size, path, visits, cents, scaled, inv in rows:
        if not 1 <= len(path) < size or not 0 < visits <= count or cents > 0 or inv <= 0:
            raise ValueError("invalid evaluation step")
        key = size, tuple(path)
        if (
            key in seen
            or path[0] != 10000
            or not math.isfinite(inv)
            or not math.isfinite(scaled)
            or scaled > 0
            or any(not 0 <= b <= a for a, b in zip(path, path[1:], strict=False))
        ):
            raise ValueError("invalid prefix")
        seen.add(key)
        if len(path) < size - 1:
            flow[key] += visits
        if len(path) > 1:
            flow[size, tuple(path[:-1])] -= visits
        advance = all((size, k, bucket) in decisions for k, bucket in enumerate(path, 1))
        for name, use in (
            ("adaptive", advance),
            ("fixed", len(path) < depth),
            ("search_all", True),
        ):
            if use:
                sums[name][0] += (scaled + cost * inv) / count
                sums[name][1] += (cents + cost * visits) / (100 * count)
                sums[name][2] += visits / count
    if any(flow.values()):
        raise ValueError("incomplete prefix flow")
    return sums


def paired_bounds(rows, seed, reps):
    """Common code draws for fixed and exhaustive contrasts in both objectives."""
    rng = random.Random(seed)
    differences = [
        tuple(row["adaptive"][i] - row[arm][i] for arm in ("fixed", "search_all") for i in (0, 1))
        for row in rows
    ]
    n = len(rows)
    draws = [[] for _ in range(4)]
    for _ in range(reps):
        sample = [differences[rng.randrange(n)] for _ in range(n)]
        for column, values in zip(draws, zip(*sample, strict=True), strict=True):
            column.append(math.fsum(values) / n)
    for column in draws:
        column.sort()
    return [[col[int(reps * q)] for q in (0.025, 0.975)] for col in draws]


def check_policies(study, inputs):
    settings = study["historical_settings"]
    check = study["reconstruction_checks"]
    n = check["historical_held_out_groups"]
    if len(inputs["test"]) != n or len(inputs["fixed"]) != settings["maximum_reveals"]:
        raise ValueError("policy sample or cap grid differs")
    reps = settings["bootstrap_replicates"]

    def close(x, y):
        if not math.isclose(x, y, abs_tol=1e-8, rel_tol=0):
            raise ValueError("historical policy reconstruction differs")

    for j, (scenario, expected) in enumerate(
        zip(settings["cost_scenarios"], check["controls"], strict=True)
    ):
        charge = fee(scenario)
        decisions, depth = refit(inputs, charge)
        if (
            expected["scenario"] != scenario["id"]
            or depth != expected["fixed_k"]
            or len(decisions) != check["continue_counts"][j]
            or expected["clusters"] != n
        ):
            raise ValueError("historical policy fit differs")
        c = float(charge)
        rows = [evaluate_steps(entry, decisions, depth, c) for entry in inputs["test"]]
        a, b, inv = inputs["first"]
        first = [(a + c * inv) / n, (b / n + c) / 100, 1.0]
        metrics = ["normalized", "usd", "reveals"]
        means = {"first": first}
        for arm in rows[0]:
            means[arm] = [
                v + math.fsum(row[arm][i] for row in rows) / n for i, v in enumerate(first)
            ]
        for arm, scores in means.items():
            for metric, value in zip(metrics, scores, strict=True):
                close(value, expected["arms"][arm][metric])
        bounds = paired_bounds(rows, settings["random_seed"] + j, reps)
        for i, arm in enumerate(("fixed", "search_all")):
            result = expected["arms"][arm]
            delta = means["adaptive"][0] - means[arm][0]
            close(delta, result["delta"])
            for actual, wanted in zip(
                bounds[2 * i : 2 * i + 2], (result["ci"], result["usd_ci"]), strict=True
            ):
                for x, y in zip(actual, wanted, strict=True):
                    close(x, y)
            print(
                scenario["id"],
                "cap",
                depth,
                "adaptive minus",
                arm,
                delta,
                bounds[2 * i],
                bounds[2 * i + 1],
            )


def derived_bytes(study, base):
    """Private only. Aggregated paths and reciprocal medians can reveal prices."""
    flags, gains, saved, sample, strict, low, policy = historical_rows(study, base)
    check_results(study, flags, gains, saved, sample, strict, low)
    runs = latency_rows(study, base)
    check_timings(study, runs)
    rows = []
    for flag, exact, avoided, sampled, same in zip(
        flags, gains, saved, sample, strict, strict=True
    ):
        row = [flag, same]
        for x in (exact, avoided, sampled):
            row.extend([x.numerator, x.denominator])
        rows.append(row)
    return (
        json.dumps({"groups": rows, "runs": runs, "policy": policy}, separators=(",", ":")) + "\n"
    ).encode()


def read_rows(rows):
    flags, gains, saved, sample, strict = [], [], [], [], []
    for row in rows:
        if (
            len(row) != 8
            or any(type(x) is not bool for x in row[:2])
            or all(row[:2])
            or any(type(x) is not int or x < 0 for x in row[2:])
            or min(row[3], row[4], row[5], row[7]) < 1
        ):
            raise ValueError("invalid derived group")
        flags.append(row[0])
        strict.append(row[1])
        gains.append(Fraction(row[2], row[3]))
        saved.append(Fraction(row[4], row[5]))
        sample.append(Fraction(row[6], row[7]))
    return flags, gains, saved, sample, strict


def verify_derived(study, payload):
    expected = study["historical_replication"]["derived_check"]["sha256"]
    if hashlib.sha256(payload).hexdigest() != expected:
        raise ValueError("derived data digest mismatch")
    data = json.loads(payload)
    if set(data) != {"groups", "runs", "policy"}:
        raise ValueError("unexpected derived fields")
    check_timings(study, data["runs"])
    check_results(study, *read_rows(data["groups"]))
    check_policies(study, data["policy"])


def verify(study, base):
    *rows, policy = historical_rows(study, base)
    check_results(study, *rows)
    check_policies(study, policy)
    check_timings(study, latency_rows(study, base))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("Usage: python -I verify_historical.py study.json [INPUT_ROOT]")
    config = Path(sys.argv[1])
    spec = json.loads(config.read_bytes())
    if len(sys.argv) == 2:
        verify_derived(spec, config.with_name("derived.json").read_bytes())
    else:
        verify(spec, Path(sys.argv[2]))
