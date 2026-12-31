"""Historical USD sensitivity. Uses only frozen inputs. No live merchant or model calls."""

import json
import random
import re
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations
from math import ceil
from pathlib import Path
from statistics import fmean, median

from autonomous_shopping_optimizer.controls import paths
from autonomous_shopping_optimizer.hidden_card_study import split_panel_decks
from autonomous_shopping_optimizer.ucp_pandora import build_ucp_panel_series

from scripts.verify_historical import latency_rows, load_panel

ROOT = Path(__file__).resolve().parents[1]
H = 14
SEED = 20261230
# Uncached input, output, tool call, GB-second, invocation. USD.
RATES = dict(
    input_million=0.75, output_million=4.50, search=0.005, gb_s=0.0000166667, request=0.0000002
)


def token_counts():
    import tiktoken

    enc = tiktoken.get_encoding("o200k_base")

    def count(obj):
        return len(enc.encode(json.dumps(obj, separators=(",", ":"))))

    history = []
    result = []
    for k in range(1, H + 1):
        quote = dict(
            merchant=f"shop-{k}",
            gtin="00012345678905",
            price_minor=2499 + k,
            currency="USD",
            available=True,
        )
        task = dict(
            instruction="Extract the current offer only if the product code matches, "
            "the currency is USD and the item is in stock. Return JSON with merchant, "
            "price_minor and eligible. Do not infer missing prices.",
            target="00012345678905",
            previous=history,
            current=quote,
        )
        out = dict(merchant=quote["merchant"], price_minor=quote["price_minor"], eligible=True)
        result.append((count(task), count(out)))
        history.append(out)
    return result


def compute(seconds):
    return RATES["request"] + 0.25 * ceil(seconds * 1000) / 1000 * RATES["gb_s"]


def schedules(times, tokens, *, hour, seconds=None, slack=0, parallel=False):
    """Expected cumulative USD costs. Paid pipeline seconds include retrieval and inference."""
    if hour < 0 or slack < 0 or (seconds is not None and seconds <= 0):
        raise ValueError("invalid time or value")
    if seconds is None and slack:
        raise ValueError("overlap only modeled on deterministic paths")
    paid = seconds is not None
    durations = [seconds] if paid else sorted(times)
    cpu = fmean(map(compute, durations))
    result = [dict(api=0, model=0, compute=0, wait=0, elapsed=0)]
    model = 0
    for k in range(1, H + 1):
        a, b = tokens[0 if parallel else k - 1]
        if paid:
            model += (a * RATES["input_million"] + b * RATES["output_million"]) / 1e6
        n = len(durations)
        elapsed = (
            sum(t * ((i / n) ** k - ((i - 1) / n) ** k) for i, t in enumerate(durations, 1))
            if parallel
            else k * fmean(durations)
        )
        result.append(
            dict(
                api=k * RATES["search"] if paid else 0,
                model=model,
                compute=k * cpu,
                wait=max(0, elapsed - slack) * hour / 3600,
                elapsed=elapsed,
            )
        )
    return result


def charges(rows):
    return [100 * sum(row[s] for s in ("api", "model", "compute", "wait")) for row in rows]


def screen(decks, filename):
    """Repeat the historical strict title screen. This cannot authenticate variants."""
    names = defaultdict(set)
    for x in load_panel(filename):
        names[x["sku"], x["domain"]].add(x.get("title") or "")
    labels = defaultdict(set)
    for d in decks:
        key = d.product_id
        for card in d.cards:
            raw = names[key, card.seller_id]
            name = next(iter(raw)) if len(raw) == 1 else ""
            labels[key].add(" ".join(re.findall("[a-z0-9]+", name.lower())))
    generic = (
        r"gift\s*card|gift\s*certificate|protect(ion)?\b|shipping insurance|"
        r"donation|warranty|store credit"
    )
    return {
        key
        for key, n in labels.items()
        if len(n) == 1 and "" not in n and not re.search(generic, next(iter(n)))
    }


def state(p, k):
    return k, len(p), 20 * p[k - 1] // p[0]


def prepare(train):
    # Original policy uses equal trajectory weights. Cap tuning uses equal codes.
    counts = Counter(x[0] for x in train)
    sums = defaultdict(Counter)
    transitions = defaultdict(Counter)
    fixed = defaultdict(Counter)
    for key, m, n, p in train:
        if len(p) != n or n > H:
            raise ValueError("historical horizon changed")
        for k, v in enumerate(p, 1):
            s = state(p, k)
            sums[s].update(dict(price=v / m, scale=1 / m, n=1))
            if k < n:
                transitions[s][state(p, k + 1)] += 1
            fixed[n, k].update(dict(price=v / m / counts[key], scale=1 / m / counts[key]))
    return sums, transitions, fixed


def fit(stats, c):
    sums, transitions, fixed = stats
    values = {}
    go = set()
    for s in sorted(sums, reverse=True):
        row = sums[s]
        stop = (row["price"] + row["scale"] * c[s[0]]) / row["n"]
        future = transitions[s]
        value = sum(values[u] * w for u, w in future.items()) / row["n"] if future else stop
        if value < stop - 1e-12:
            go.add(s)
        values[s] = min(stop, value)

    def loss(k):
        return sum(
            row["price"] + row["scale"] * c[j] for (n, j), row in fixed.items() if j == min(k, n)
        )

    return go, min(range(1, H + 1), key=loss)


def depth(p, go):
    return next((k for k in range(1, len(p)) if state(p, k) not in go), len(p))


def summarize(rows, keys):
    sample = [rows[key] for key in sorted(keys)]
    means = [fmean(v) for v in zip(*sample, strict=True)]
    result = dict(
        zip(
            (
                "adaptive_usd",
                "cap_usd",
                "all_usd",
                "two_usd",
                "parallel_cap_usd",
                "adaptive_calls",
                "all_calls",
                "stop_early_share",
                "unseen_stop_share",
                "normalized_cap_minus_adaptive",
                "normalized_all_minus_adaptive",
                "parallel_all_usd",
            ),
            means,
            strict=True,
        )
    )
    rng = random.Random(SEED)
    # Paired by code across all arms, dates and draws. No re-fit inside this interval.
    diffs = [(v[1] - v[0], v[2] - v[0], v[3] - v[2], v[9]) for v in sample]
    reps = [
        tuple(map(fmean, zip(*rng.choices(diffs, k=len(sample)), strict=True))) for _ in range(2000)
    ]
    for name, col in zip(
        (
            "cap_minus_adaptive_usd",
            "all_minus_adaptive_usd",
            "two_minus_all_usd",
            "normalized_cap_minus_adaptive",
        ),
        zip(*reps, strict=True),
        strict=True,
    ):
        s = sorted(col)
        result[name + "_range"] = [round(s[50], 8), round(s[1950], 8)]
    return {k: round(v, 8) if isinstance(v, float) else v for k, v in result.items()}


def score(stats, test, strict, c, par):
    go, cap = fit(stats, c)
    _, pcap = fit(stats, par)
    by_code = defaultdict(list)
    for key, m, n, p in test:
        j = depth(p, go)
        f, b, t = min(n, cap), min(n, pcap), min(n, 2)
        a = p[j - 1] + c[j]
        fixed = p[f - 1] + c[f]
        full = p[-1] + c[n]
        by_code[key].append(
            (
                a / 100,
                fixed / 100,
                full / 100,
                (p[t - 1] + c[t]) / 100,
                (p[b - 1] + par[b]) / 100,
                j,
                n,
                j < n,
                j < n and state(p, j) not in stats[0],
                (fixed - a) / m,
                (full - a) / m,
                (p[-1] + par[n]) / 100,
            )
        )
    rows = {k: tuple(map(fmean, zip(*v, strict=True))) for k, v in by_code.items()}
    return dict(
        cap=cap,
        parallel_cap=pcap,
        all_codes=summarize(rows, rows),
        exact_titles=summarize(rows, strict),
    )


def last_seller(decks, eligible):
    """Conditional value of the last seller, exact over orders. Only three-seller dates."""
    cases = defaultdict(lambda: defaultdict(list))
    for d in decks:
        if d.product_id in eligible and len(d.cards) == 3:
            for x, y, z in permutations(card.price_minor for card in d.cards):
                cases[d.product_id][x == y].append(max(0, min(x, y) - z))
    return {
        k: {t: (len(v), sum(v), sum(x > 0 for x in v)) for t, v in data.items()}
        for k, data in cases.items()
    }


def signals(cases):
    out = {}
    for tie in (True, False):
        mass = gain = wins = improvers = seen = 0
        for row in cases.values():
            n = sum(v[0] for v in row.values())
            count, total, pos = row.get(tie, (0, 0, 0))
            seen += count > 0
            improvers += pos > 0
            mass += Fraction(count, n)
            gain += Fraction(total, n)
            wins += Fraction(pos, n)
        out["equal" if tie else "different"] = dict(
            codes_seen=seen,
            codes_improving=improvers,
            probability=float(mass / len(cases)),
            mean_gain_cents=float(gain / mass),
            win_rate=float(wins / mass),
        )
    return out


def conditional(train, held, fee):
    """Separate post hoc dollar objective. First two quotes are already sunk."""
    go = {
        tie: train["equal" if tie else "different"]["mean_gain_cents"] > fee
        for tie in (True, False)
    }
    savings = []
    for row in held.values():
        n = sum(v[0] for v in row.values())
        margins = {t: (v[1] - fee * v[0]) / n for t, v in row.items()}
        adaptive = sum(g for t, g in margins.items() if go[t])
        savings.append((adaptive, adaptive - sum(margins.values())))
    two, three = zip(*savings, strict=True)
    return dict(
        equal_search=go[True],
        different_search=go[False],
        cents_vs_two=fmean(two),
        cents_vs_three=fmean(three),
        worst_leave_one_out_vs_two=(sum(two) - max(two)) / (len(two) - 1),
        worst_leave_one_out_vs_three=(sum(three) - max(three)) / (len(three) - 1),
    )


def run():
    spec = json.loads((ROOT / "research/track-a.json").read_bytes())
    cfg = json.loads((ROOT / "research/hidden-card-analysis.json").read_bytes())
    times = [ms / 1000 for group in latency_rows(spec, ROOT) for ms, _ in group]
    data = ROOT / "data/ucp"
    decks, _ = build_ucp_panel_series(data, cfg["ucp_pandora_observation_dates"])
    a, b = split_panel_decks(
        decks, seed=cfg["random_seed"], calibration_fraction=cfg["calibration_fraction"]
    )
    strict = screen(b, data / spec["audit"]["metadata"])
    calibration = last_seller(a, screen(a, data / spec["audit"]["metadata"]))
    held = last_seller(b, strict)
    learned = signals(calibration)
    train = list(paths(a, cfg))
    test = list(paths(b, cfg))
    sizes = [len({d.product_id for d in g}) for g in (a, b)]
    if (sizes, len(strict), len(times), cfg["relative_price_bin_basis_points"]) != (
        [2072, 1381],
        47,
        77,
        500,
    ):
        raise ValueError("archive differs")
    stats = prepare(train)
    tokens = token_counts()
    result = dict(
        scope="Historical USD code audit only. Simulated charges. No spend measured.",
        split=sizes,
        three_seller=dict(
            train_n=len(calibration), test_n=len(held), train=learned, held=signals(held)
        ),
        exact_titles=len(strict),
        test_paths=len(test),
        tokens=tokens,
        rates=RATES,
        pilot=dict(n=len(times), mean=fmean(times), median=median(times)),
        scenarios={},
    )
    for name, hour, seconds, slack in [
        ("direct", 25.81, None, 0),
        ("background", 0, 2, 0),
        ("overlap4", 25.81, 2, 4),
        ("paid2_ride", 19, 2, 0),
        ("paid2", 25.81, 2, 0),
        ("paid2_large", 25.81, 2, 0),
        ("paid8", 25.81, 8, 0),
        ("paid32", 25.81, 32, 0),
        ("old_workload", 25.81, 30, 0),
        ("legacy", 300, 30, 0),
    ]:
        serial, parallel = [
            schedules(times, tokens, hour=hour, seconds=seconds, slack=slack, parallel=p)
            for p in (False, True)
        ]
        if name == "paid2_large":
            for rows in (serial, parallel):
                for k, row in enumerate(rows):
                    row["model"] += k * 2000 * RATES["input_million"] / 1e6
        if name == "old_workload":
            for rows in (serial, parallel):
                for k, row in enumerate(rows):
                    row.update(api=k * 0.01, model=k * 0.01275)
        c, par = charges(serial), charges(parallel)
        if name == "legacy":
            c = par = [252.275 * i for i in range(H + 1)]
        detail = score(stats, test, strict, c, par)
        detail["third_after_two"] = conditional(learned, held, c[3] - c[2])
        if name != "legacy":
            detail.update(
                hour=hour,
                seconds=seconds,
                slack=slack,
                first_usd=serial[1],
                incremental_cents=[round(b - a, 7) for a, b in zip(c[:-1], c[1:], strict=True)],
                parallel_total_cents=list(map(lambda x: round(x, 7), par)),
            )
        else:
            detail["control"] = "Original flat $2.52275. No parallel adjustment."
        result["scenarios"][name] = detail
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
