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
from autonomous_shopping_optimizer.hidden_card_study import EmpiricalPolicy, trajectory_records
from autonomous_shopping_optimizer.replay import SellerDeck, seller_order
from autonomous_shopping_optimizer.variant_evidence import clean, operator_key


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

    # A seller changing owner labels across dates would corrupt clustered
    # diagnostics even if each individual deck had distinct company IDs.
    labels = {}
    owners = {}
    for deck in calibration + evaluation:
        operators = set()
        companies = set()
        for card in deck.cards:
            key = operator_key(card.seller_id)
            company = clean(card.company_id)
            if key in operators or company in companies:
                raise ValueError("repeated operator or company in reviewed deck")
            if (
                owners.setdefault(key, company) != company
                or labels.setdefault(company, card.company_id) != card.company_id
            ):
                raise ValueError("inconsistent owner labels across reviewed decks")
            operators.add(key)
            companies.add(company)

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
        stamp = d.deck_id[len(prefix) : -len("::reviewed-v2")]
        parsed = date.fromisoformat(stamp)
        if parsed.isoformat() != stamp:
            raise ValueError("use a canonical product-day")
        return parsed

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


def _score(train, test, schedule, objective, original=None):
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
        if original is not None:
            outcomes["original_serial"] = (adaptive_depth(row[3], row[2], original), False)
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


def _resample(groups, keys):
    # Assign each sampled copy a unique cluster label to preserve multiplicities.
    return [(j, *p[1:]) for j, key in enumerate(keys) for p in groups[key]]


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


def _original_stats(decks, config, fee):
    """Cache exact stop-loss sums and transition counts by calibration product."""
    by_product = defaultdict(dict)
    for deck in decks:
        states = by_product[deck.product_id]
        for rep in range(config["permutations_per_product"]):
            records = trajectory_records(
                deck,
                seller_order(deck, seed=config["random_seed"], replicate=rep),
                inspection_cost_minor=Fraction(str(fee)),
                max_reveals=min(len(deck.cards), config["maximum_reveals"]),
                bin_basis_points=500,
            )
            for record in records:
                total, transitions = states.setdefault(record.key, (0, Counter()))
                transitions[record.next_key] += 1
                states[record.key] = (total + record.stop_loss, transitions)
    return by_product


def _original_refit(stats, multiplicities):
    """Same normalized deck weights and stopping ties as fit_empirical_policy."""
    costs = defaultdict(Fraction)
    counts = defaultdict(Counter)
    for key, copies in multiplicities.items():
        for state, (total, transitions) in stats[key].items():
            costs[state] += copies * total
            for child, n in transitions.items():
                counts[state][child] += copies * n
    values, actions = {}, set()
    for state in sorted(costs, reverse=True):
        # Depth is the first coordinate. A state with budget left has no terminal rows.
        children = counts[state]
        best = costs[state]
        if None not in children:
            continuation = sum(values[child] * n for child, n in children.items())
            if continuation < best:
                actions.add(state)
                best = continuation
        values[state] = best / children.total()
    return EmpiricalPolicy("adaptive_dynamic", frozenset(actions), 500)


def _paired(products, comparator):
    return fmean(v["scale_aware"]["loss"] - v[comparator]["loss"] for v in products.values())


def _reviewed_summary(objective, fixed, products):
    averages = {
        name: {
            metric: fmean(v[name][metric] for v in products.values())
            for metric in ("loss", "calls", "unseen_fraction")
        }
        for name in next(iter(products.values()))
    }
    historical = averages.pop("original_serial", None)
    if historical is not None:
        historical.pop("unseen_fraction")
        historical["fit"] = "historical normalized deck-level rule"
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
    # The original rule is serial and always fits normalized losses. Reuse
    # its refit across reporting objectives with the same per-reveal charge.
    stats = {
        fee: _original_stats(calibration, config, fee)
        for fee in {s.charge(1) for _, s in specs.values() if s.width == 1}
    }

    def originals(keys):
        weights = Counter(keys)
        return {fee: _original_refit(cache, weights) for fee, cache in stats.items()}

    def score(a, b, objective, schedule, policies):
        old = policies[schedule.charge(1)] if schedule.width == 1 else None
        return _score(a, b, schedule, objective, old)

    summaries = {}
    draws = {}
    fitted = originals(fitting.keys())
    for name, (objective, schedule) in specs.items():
        fixed, products = score(train, test, objective, schedule, fitted)
        summaries[name] = _reviewed_summary(objective, fixed, products)
        arms = next(iter(products.values()))
        draws[name] = {arm: [] for arm in arms if arm != "scale_aware"}
        summaries[name]["scale_aware_minus"] = {
            arm: {"difference": _paired(products, arm)} for arm in draws[name]
        }

    rng = random.Random(config["random_seed"])
    paired_draws = {name: [] for name in matched}
    for _ in range(refits):
        keys = rng.choices(list(fitting), k=len(fitting))
        train_draw = _resample(fitting, keys)
        test_draw = _resample(scoring, rng.choices(list(scoring), k=len(scoring)))
        policies = originals(keys)
        adaptive_loss = {}
        for name, (objective, schedule) in specs.items():
            _, boot = score(train_draw, test_draw, objective, schedule, policies)
            for arm in draws[name]:
                draws[name][arm].append(_paired(boot, arm))
            adaptive_loss[name] = _arm_loss(boot, "scale_aware")
        for name in matched:
            paired_draws[name].append(adaptive_loss[name] - adaptive_loss["primary"])
    for name, summary in summaries.items():
        for arm, results in draws[name].items():
            summary["scale_aware_minus"][arm]["pointwise_interval"] = _pointwise_interval(results)
        summary.update(
            calibration_groups=len(fitting),
            refits=refits,
            pointwise_interval=summary["scale_aware_minus"]["fixed"]["pointwise_interval"],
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


def evaluation_sensitivity(calibration, evaluation, config, schedule, objective):
    """Hold calibration fixed and expose sparse dates and seller-count strata."""
    validate_split(calibration, evaluation)
    train = list(paths(calibration, config))
    fixed = _cap(train, schedule, objective)
    model = _fit(train, schedule, objective, True)
    cells = defaultdict(list)
    for deck in evaluation:
        day = deck.deck_id.rsplit("@", 1)[1].split("::")[0]
        size = "three" if len(deck.cards) == 3 else "four_or_more"
        losses = []
        for row in paths([deck], config):
            k, _ = _apply(row, model, schedule, True)
            losses.append(
                _loss(row, k, schedule, objective)
                - _loss(row, min(fixed, len(row[3])), schedule, objective)
            )
        cells[deck.product_id].append((day, size, fmean(losses)))

    def subset(keep):
        products = []
        for rows in cells.values():
            retained = [x for day, size, x in rows if keep(day, size)]
            if retained:
                products.append(fmean(retained))
        return {
            "groups": len(products),
            "scale_aware_minus_fixed": fmean(products) if products else None,
        }

    days = sorted({day for rows in cells.values() for day, _, _ in rows})
    return {
        "fixed_depth": fixed,
        "omitting_date": {d: subset(lambda day, size, d=d: day != d) for d in days},
        "by_owner_count": {
            n: subset(lambda day, size, n=n: size == n) for n in ("three", "four_or_more")
        },
    }
