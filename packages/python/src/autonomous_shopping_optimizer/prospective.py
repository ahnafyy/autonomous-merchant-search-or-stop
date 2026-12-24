"""Development tools for a fresh, adjudicated replay. No automatic holdout evaluation."""

from __future__ import annotations

import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from datetime import date
from fractions import Fraction
from statistics import fmean, quantiles

from autonomous_shopping_optimizer.controls import adaptive_depth, paths
from autonomous_shopping_optimizer.hidden_card_study import fit_empirical_policy
from autonomous_shopping_optimizer.replay import SellerDeck


@dataclass(frozen=True)
class Schedule:
    """Fixed-duration calls with bounded concurrency. All amounts in USD cents."""

    per_call: float
    wait_per_round: float
    width: int = 1

    def __post_init__(self):
        if type(self.width) is not int or self.width < 1:
            raise ValueError("positive integer batch width required")
        for value in (self.per_call, self.wait_per_round):
            if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                raise ValueError("finite nonnegative cost required")

    def charge(self, count):
        if type(count) is not int or count < 0:
            raise ValueError("invalid call count")
        return count * self.per_call + math.ceil(count / self.width) * self.wait_per_round

    def gates(self, horizon):
        return [*range(self.width, horizon, self.width), horizon]


def validate_split(calibration: list[SellerDeck], evaluation: list[SellerDeck]) -> None:
    """For the primary contrast, later dates AND different canonical product keys."""
    if not calibration or not evaluation:
        raise ValueError("empty split")
    if {d.product_id for d in calibration} & {d.product_id for d in evaluation}:
        raise ValueError("overlapping products")

    def day(d):
        prefix = d.product_id + "@"
        if (
            not d.deck_id.startswith(prefix)
            or not d.deck_id.endswith("::reviewed-v2")
            or not d.product_id.startswith("review:")
            or d.currency != "USD"
            or len(d.cards) < 3
            or any(type(c.price_minor) is not int for c in d.cards)
        ):
            raise ValueError("need reviewed USD product decks")
        return date.fromisoformat(d.deck_id[len(prefix) : -len("::reviewed-v2")])

    if max(map(day, calibration)) >= min(map(day, evaluation)):
        raise ValueError("holdout must come later")
    ids = [d.deck_id for d in calibration + evaluation]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate product-day")


def _state(path, depth, schedule, aware):
    """Only prefix values and pre-observed horizon enter a state."""
    _, _, sellers, prices = path
    best = prices[depth - 1]
    relative = 20 * best // prices[0]
    next_depth = min(depth + schedule.width, len(prices))
    incremental = schedule.charge(next_depth) - schedule.charge(depth)
    scale = ()
    if aware:
        fee_bucket = math.floor(math.log2(incremental / best)) if incremental else None
        scale = (math.floor(math.log2(best)), fee_bucket)
    return (sellers, len(prices), depth, relative, *scale)


def _loss(path, k, schedule, objective):
    total = path[3][k - 1] + schedule.charge(k)
    if objective == "usd":
        return total / 100
    if objective == "normalized":
        return total / path[1]
    raise ValueError("unknown objective")


def _fit(train, schedule, objective, aware):
    """Backward empirical gains in the same paths, with equal total weight per product."""
    counts = Counter(row[0] for row in train)
    terminal = [len(row[3]) for row in train]
    stages = defaultdict(list)
    for i, n in enumerate(terminal):
        for t in schedule.gates(n)[:-1]:
            stages[t].append(i)
    lookup = {}
    for depth in sorted(stages, reverse=True):
        groups = defaultdict(list)
        for i in stages[depth]:
            groups[_state(train[i], depth, schedule, aware)].append(i)
        for key, members in groups.items():
            gain = math.fsum(
                (
                    _loss(train[i], depth, schedule, objective)
                    - _loss(train[i], terminal[i], schedule, objective)
                )
                / counts[train[i][0]]
                for i in members
            )
            lookup[key] = gain > 0
            if gain <= 0:
                for i in members:
                    terminal[i] = depth
    return lookup


def _apply(row, lookup, schedule, aware):
    for t in schedule.gates(len(row[3]))[:-1]:
        state = _state(row, t, schedule, aware)
        if state not in lookup:
            return t, True
        if not lookup[state]:
            return t, False
    return len(row[3]), False


def _cap(train, schedule, objective):
    counts = Counter(r[0] for r in train)

    def loss(k):
        return math.fsum(
            _loss(r, min(k, len(r[3])), schedule, objective) / counts[r[0]] for r in train
        )

    return min(range(1, max(len(r[3]) for r in train) + 1), key=loss)


def _score(train, test, schedule, objective):
    fixed = _cap(train, schedule, objective)
    models = {
        name: _fit(train, schedule, objective, aware)
        for name, aware in [("ratio_only", False), ("scale_aware", True)]
    }
    means = defaultdict(lambda: defaultdict(list))
    for row in test:
        n = len(row[3])
        # A committed fixed cap may launch a smaller last batch. An adaptive
        # rule can react only once the entire current batch has returned.
        outcomes = {
            "fixed": (min(fixed, n), False),
            "two": (min(2, n), False),
            "first": (1, False),
            "all": (n, False),
        }
        for name, model in models.items():
            outcomes[name] = _apply(row, model, schedule, name == "scale_aware")
        for name, (k, unseen) in outcomes.items():
            means[row[0]][name].append((_loss(row, k, schedule, objective), k, unseen))
    metrics = ("loss", "calls", "unseen_fraction")
    products = {
        pid: {
            name: dict(zip(metrics, map(fmean, zip(*items, strict=True)), strict=True))
            for name, items in arms.items()
        }
        for pid, arms in means.items()
    }
    return fixed, products


def _resample(groups, rng):
    # Assign each sampled copy a unique cluster label to preserve multiplicities.
    return [
        (j, *p[1:])
        for j, g in enumerate(rng.choices(list(groups.values()), k=len(groups)))
        for p in g
    ]


def _by_product(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row[0]].append(row)
    return groups


def _contrast(products):
    return fmean(v["scale_aware"]["loss"] - v["fixed"]["loss"] for v in products.values())


def _arm_loss(products, name):
    return fmean(v[name]["loss"] for v in products.values())


def _pointwise_interval(draws):
    endpoints = quantiles(draws, n=40, method="inclusive")
    return [endpoints[0], endpoints[-1]]


def _reviewed_summary(calibration, test, config, schedule, objective, fixed, products):
    averages = {
        name: {
            metric: fmean(v[name][metric] for v in products.values())
            for metric in ("loss", "calls", "unseen_fraction")
        }
        for name in next(iter(products.values()))
    }
    # Replay the historical implementation as a separate descriptive comparator.
    # It fits normalized deck-level losses, even when evaluated in dollars.
    historical = None
    if schedule.width == 1:
        policy = fit_empirical_policy(
            calibration,
            seed=config["random_seed"],
            permutations=config["permutations_per_product"],
            inspection_cost_minor=Fraction(str(schedule.charge(1))),
            maximum_reveals=config["maximum_reveals"],
            bin_basis_points=500,
        )
        totals = defaultdict(list)
        for row in test:
            k = adaptive_depth(row[3], row[2], policy)
            totals[row[0]].append((_loss(row, k, schedule, objective), k))
        historical = {
            "loss": fmean(fmean(v[0] for v in obs) for obs in totals.values()),
            "calls": fmean(fmean(v[1] for v in obs) for obs in totals.values()),
            "fit": "historical normalized deck-level rule",
        }
    return {
        "objective": objective,
        "fixed_depth": fixed,
        "original_serial": historical,
        "groups": len(products),
        "arms": averages,
        "scale_aware_minus_fixed": _contrast(products),
        "dependence": "product resampling only, shared merchant sensitivity required",
    }


def compare_reviewed_design(calibration, evaluation, config, primary, secondary, *, refits):
    """Refit declared comparisons using common product and seller-order draws.

    Within each replicate, sample calibration and evaluation products separately.
    Use both samples in every scenario. A cross-schedule contrast compares the
    scale-aware policies and requires the same outcome units.
    """
    validate_split(calibration, evaluation)
    if type(refits) is not int or refits < 40:
        raise ValueError("at least 40 draws needed for percentile endpoints")
    if config["permutations_per_product"] < 1 or config["maximum_reveals"] < 2:
        raise ValueError("invalid replay budget")
    if "primary" in secondary:
        raise ValueError("reserve the primary comparison name")
    train = list(paths(calibration, config))
    test = list(paths(evaluation, config))
    fitting, scoring = _by_product(train), _by_product(test)
    if min(len(fitting), len(scoring)) < 2:
        raise ValueError("insufficient independent product groups")

    specs = {"primary": primary, **secondary}
    matched = [name for name, spec in secondary.items() if spec[0] == primary[0]]
    summaries = {}
    for name, (objective, schedule) in specs.items():
        fixed, products = _score(train, test, schedule, objective)
        summaries[name] = _reviewed_summary(
            calibration, test, config, schedule, objective, fixed, products
        )

    rng = random.Random(config["random_seed"])
    within_draws = {name: [] for name in specs}
    paired_draws = {name: [] for name in matched}
    for _ in range(refits):
        train_draw = _resample(fitting, rng)
        test_draw = _resample(scoring, rng)
        adaptive_loss = {}
        for name, (objective, schedule) in specs.items():
            _, boot = _score(train_draw, test_draw, schedule, objective)
            within_draws[name].append(_contrast(boot))
            adaptive_loss[name] = _arm_loss(boot, "scale_aware")
        for name in matched:
            paired_draws[name].append(adaptive_loss[name] - adaptive_loss["primary"])
    for name, summary in summaries.items():
        summary.update(
            calibration_groups=len(fitting),
            refits=refits,
            pointwise_interval=_pointwise_interval(within_draws[name]),
        )

    def adaptive_mean(name):
        return summaries[name]["arms"]["scale_aware"]["loss"]

    return summaries, {
        name: {
            "objective": primary[0],
            "estimand": "scale-aware loss under secondary schedule minus primary schedule",
            "difference": adaptive_mean(name) - adaptive_mean("primary"),
            "pointwise_interval": _pointwise_interval(paired_draws[name]),
            "refits": refits,
        }
        for name in matched
    }


def compare_reviewed(calibration, evaluation, config, schedule, objective, *, refits):
    """Bootstrap the adaptive versus fixed contrast in one objective and schedule."""
    comparisons, _ = compare_reviewed_design(
        calibration, evaluation, config, (objective, schedule), {}, refits=refits
    )
    return comparisons["primary"]


def plan_precision(differences, sizes, *, half_width, seed, replicates):
    """Development-only simulation of paired-mean error, conditional on an existing fit.

    An input difference is one independent product's paired loss difference.
    Monte Carlo coverage is a planning diagnostic, not achieved power.
    """
    if (
        len(differences) < 2
        or not all(math.isfinite(x) for x in differences)
        or len(set(differences)) == 1
        or not math.isfinite(half_width)
        or half_width <= 0
        or replicates < 1
        or not sizes
        or any(type(n) is not int or n < 2 for n in sizes)
    ):
        raise ValueError("need varying pilot product differences and a valid design")
    rng = random.Random(seed)
    center = fmean(differences)
    output = []
    for n in sorted(set(sizes)):
        errors = [abs(fmean(rng.choices(differences, k=n)) - center) for _ in range(replicates)]
        rate = fmean(e <= half_width for e in errors)
        output.append(
            {
                "products": n,
                "within_target": rate,
                "mc_se": math.sqrt(rate * (1 - rate) / replicates),
            }
        )
    return output


def company_influence(calibration, evaluation, config, schedule, objective):
    """Omit one owner at a time from both cohorts, refit and report attrition.

    This stress test changes the accessible market. It is not a variance estimator.
    """
    validate_split(calibration, evaluation)
    owners = sorted({c.company_id for d in [*calibration, *evaluation] for c in d.cards})

    def remaining(decks, omitted):
        result = []
        for deck in decks:
            cards = tuple(c for c in deck.cards if c.company_id != omitted)
            if len(cards) >= 3:
                result.append(replace(deck, cards=cards))
        return result

    results = []
    for owner in owners:
        train = remaining(calibration, owner)
        test = remaining(evaluation, owner)
        ntrain, ntest = (len({d.product_id for d in cohort}) for cohort in [train, test])
        result = {
            "omitted": owner,
            "calibration_groups": ntrain,
            "evaluation_groups": ntest,
            "fixed_depth": None,
            "scale_aware_minus_fixed": None,
        }
        # Keep infeasible deletions visible, especially in three-seller markets.
        if min(ntrain, ntest) >= 2:
            fixed, products = _score(
                list(paths(train, config)), list(paths(test, config)), schedule, objective
            )
            result.update(fixed_depth=fixed, scale_aware_minus_fixed=_contrast(products))
        results.append(result)
    return results
