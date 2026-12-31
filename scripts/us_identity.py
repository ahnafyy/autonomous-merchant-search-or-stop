"""Price-blind title evidence on the historical held-out USD codes."""

import gzip
import json
import random
import re
import unicodedata
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    with gzip.open(ROOT / "data/ucp" / name, "rt", encoding="utf8") as f:
        for line in f:
            yield json.loads(line)


def sample():
    settings = json.loads((ROOT / "research/hidden-card-analysis.json").read_bytes())
    panels = defaultdict(list)
    for d in settings["ucp_pandora_observation_dates"]:
        daily = defaultdict(set)
        for r in rows(f"panel-observations-{d}.jsonl.gz"):
            if (
                r["present"] is True
                and r.get("price_currency") == "USD"
                and type(r.get("price_amount")) is int
                and r["price_amount"] > 0
                and r["sku"]
                and r["domain"]
            ):
                daily[r["sku"]].add(r["domain"])
        for k, v in daily.items():
            if len(v) >= 3:
                panels[k].append(sorted(v))
    codes = sorted(panels)
    random.Random(settings["random_seed"]).shuffle(codes)
    held = codes[round(len(codes) * settings["calibration_fraction"]) :]
    titles = defaultdict(set)
    for r in rows("panel-2026-09-02-expanded.jsonl.gz"):
        titles[r["sku"], r["domain"]].add(r.get("title") or "")
    for k in held:
        yield (
            k,
            [
                [next(iter(titles[k, d])) if len(titles[k, d]) == 1 else "" for d in day]
                for day in panels[k]
            ],
        )


def words(t):
    return re.findall("[a-z0-9]+", t.lower())


def flagged(days):
    return any(
        not set(a) & set(b)
        for day in days
        for a, b in combinations(filter(bool, map(words, day)), 2)
    )


def valid(k):
    return (
        len(k) in (8, 12, 13, 14)
        and k.isascii()
        and k.isdigit()
        and len(set(k)) > 1
        and sum(int(c) * (1 + 2 * (i % 2)) for i, c in enumerate(k[::-1])) % 10 == 0
    )


GENERIC = (
    r"gift\s*card|gift\s*certificate|protect(ion)?\b|shipping insurance|"
    r"donation|warranty|store credit"
)


def exact(days):
    names = {" ".join(words(t)) for day in days for t in day}
    return len(names) == 1 and all(names) and not re.search(GENERIC, next(iter(names)))


def normalize(t):
    t = t.replace("â„¢", "™")
    s = unicodedata.normalize("NFC", t.casefold()).replace("®", "").replace("™", "")
    s = re.sub(r"['’]", "", s)
    s = re.sub(r'(?<=\d)["″]', " inch ", s)
    s = re.sub(r"(?<=\d)\s*[x×]\s*(?=\d)", " x ", s)
    s = re.sub(r"(?<=\d)\s*(?:inches|inch)\b", " inch ", s)
    s = re.sub(r"(?<=\d)\s*(mm|cm|ml|oz|kg|lb|gb|tb|kw|w|ft|ct|pk)\b", r" \1", s)
    return tuple(re.findall(r"\d+(?:\.\d+)?|[^\W\d_]+|[+/]", s))


VARIANTS = set(
    [
        "red",
        "green",
        "blue",
        "black",
        "white",
        "grey",
        "gray",
        "pink",
        "yellow",
        "orange",
        "brown",
        "navy",
        "gold",
        "silver",
        "purple",
        "clear",
        "left",
        "right",
        "new",
        "used",
        "refurbished",
        "open",
        "box",
        "single",
        "pack",
        "pair",
        "bundle",
        "kit",
        "only",
        "replacement",
        "plus",
        "pro",
        "max",
        "mini",
        "xl",
        "xxl",
        "xs",
        "small",
        "medium",
        "large",
        "regular",
        "inch",
        "mm",
        "cm",
        "ml",
        "oz",
        "kg",
        "lb",
        "gb",
        "tb",
        "kw",
        "w",
        "ft",
        "ct",
        "pk",
        "/",
        "+",
    ]
)


def compatible(a, b, barcode):
    if not a or not b or re.search(GENERIC, " ".join(a)) or re.search(GENERIC, " ".join(b)):
        return False
    if a == b:
        return True

    def spec(v):
        return Counter(x for x in v if x[0].isdigit() or x in VARIANTS)

    if spec(a) != spec(b):
        return False
    common = set(a) & set(b)
    meaningful = {x for x in common if x.isalpha() and len(x) > 2 and x not in VARIANTS}
    if barcode and len(meaningful) >= 2 and (set(a) <= set(b) or set(b) <= set(a)):
        return True
    return len(meaningful) >= 3 and len(common) / len(set(a) | set(b)) >= 0.75


def classify(k, days):
    eligible = [tuple(map(normalize, day)) for day in days]

    def match(group):
        return all(compatible(a, b, valid(k)) for a, b in combinations(group, 2))

    unique = {t for day in eligible for t in day}
    if all(t and not re.search(GENERIC, " ".join(t)) for t in unique) and match(unique):
        if exact(days):
            return "original_exact"
        return "full_review"
    if any(match(g) for day in eligible for g in combinations(day, 3)):
        return "subset_review"
    return "unresolved"


def duplicate_pair(days):
    for day in days:
        counts = Counter(" ".join(words(t)) for t in day if words(t))
        if any(
            n >= 2 and any(set(a.split()).isdisjoint(b.split()) for b in counts)
            for a, n in counts.items()
        ):
            return True
    return False


def report():
    data = list(sample())
    result = {}
    for status in (True, False):
        group = [(k, d) for k, d in data if flagged(d) == status]
        result["flagged" if status else "other"] = dict(
            codes=len(group),
            baseline_exact=sum(exact(d) for k, d in group),
            duplicate_plus_unrelated_words=sum(duplicate_pair(d) for k, d in group),
            short_numeric=sum(k.isascii() and k.isdigit() and len(k) <= 5 for k, d in group),
            incomplete=sum(any(not words(t) for day in d for t in day) for k, d in group),
            checksum_shape=sum(valid(k) for k, d in group),
            screens=dict(sorted(Counter(classify(k, d) for k, d in group).items())),
        )
    return result


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
