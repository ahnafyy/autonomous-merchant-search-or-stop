"""Plan product counts under explicit development-only uncertainty scenarios."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, replace
from statistics import fmean, quantiles

from autonomous_shopping_optimizer.controls import paths
from autonomous_shopping_optimizer.prospective import _contrast, _score


@dataclass(frozen=True)
class Scenario:
    """Stress inputs, with log price shifts and probabilities supplied by the design."""

    bundle_eligibility: float
    owner_outage: float
    persistent_owner_log_sd: float
    wave_owner_log_sd: float

    def __post_init__(self):
        for probability in (self.bundle_eligibility, self.owner_outage):
            if not math.isfinite(probability) or not 0 <= probability <= 1:
                raise ValueError("probabilities must be between zero and one")
        for deviation in (self.persistent_owner_log_sd, self.wave_owner_log_sd):
            if not math.isfinite(deviation) or not 0 <= deviation <= 1:
                raise ValueError("log price standard deviations must be between zero and one")


def _owners_for_wave(owners, persistent, scenario, rng):
    # The same owner shock or outage affects every product in this collection wave.
    return {
        owner: math.exp(persistent[owner] + rng.gauss(0, scenario.wave_owner_log_sd))
        for owner in owners
        if rng.random() >= scenario.owner_outage
    }


def _cohort(templates, attempted, factors, eligible, name, rng):
    cohort = []
    for i in range(attempted):
        template = rng.choice(templates)
        if rng.random() >= eligible:
            continue
        cards = tuple(
            replace(c, price_minor=max(1, round(c.price_minor * factors[c.company_id])))
            for c in template.cards
            if c.company_id in factors
        )
        if len(cards) >= 3:
            product = f"simulation-{name}-{i}"
            cohort.append(replace(template, product_id=product, deck_id=product, cards=cards))
    return cohort


def simulate(templates, designs, config, schedule, objective, scenario, *, replicates, seed):
    """Return feasibility and finite-sample dispersion under an assumed data generator.

    Each template represents one distinct verified development product. Sample with
    replacement to generate synthetic products. Refit the adaptive rule and choose
    the fixed cap in each replicate, then score product-paired outcomes on a separate
    simulated wave. The dispersion conditions on both waves having enough products
    to fit and score. It is neither a predicted study confidence interval nor power.
    """
    if (
        len(templates) < 2
        or len({d.product_id for d in templates}) != len(templates)
        or any(
            not d.deck_id.endswith("::development-v1")
            or len(d.cards) < 3
            or d.currency != "USD"
            or any(type(c.price_minor) is not int for c in d.cards)
            for d in templates
        )
    ):
        raise ValueError("need distinct verified development products, one deck per product")
    if type(replicates) is not int or replicates < 40:
        raise ValueError("need at least 40 simulation replicates")
    if (
        objective not in {"usd", "normalized"}
        or config["permutations_per_product"] < 1
        or config["maximum_reveals"] < 2
        or not designs
        or any(
            len(design) != 2 or any(type(n) is not int or n < 2 for n in design)
            for design in designs
        )
    ):
        raise ValueError("invalid simulation design")
    ordered = sorted(templates, key=lambda d: d.product_id)
    owners = sorted({c.company_id for deck in ordered for c in deck.cards})
    results = []
    for calibration_n, evaluation_n in sorted(set(map(tuple, designs))):
        rng = random.Random(seed)
        contrasts = []
        calibration_retained, evaluation_retained = [], []
        for replicate in range(replicates):
            persistent = {owner: rng.gauss(0, scenario.persistent_owner_log_sd) for owner in owners}
            cohorts = []
            for name, n in (("calibration", calibration_n), ("evaluation", evaluation_n)):
                factors = _owners_for_wave(owners, persistent, scenario, rng)
                cohorts.append(_cohort(ordered, n, factors, scenario.bundle_eligibility, name, rng))
            calibration, evaluation = cohorts
            calibration_retained.append(len(calibration))
            evaluation_retained.append(len(evaluation))
            if min(len(calibration), len(evaluation)) < 2:
                continue
            iteration = {**config, "random_seed": f"{config['random_seed']}:{seed}:{replicate}"}
            _, products = _score(
                list(paths(calibration, iteration)),
                list(paths(evaluation, iteration)),
                schedule,
                objective,
            )
            contrasts.append(_contrast(products))
        success = len(contrasts) / replicates
        interval = None
        if len(contrasts) >= 40:
            cuts = quantiles(contrasts, n=40, method="inclusive")
            interval = [cuts[0], cuts[-1]]
        results.append(
            {
                "attempted_calibration_products": calibration_n,
                "attempted_evaluation_products": evaluation_n,
                "mean_retained_calibration": fmean(calibration_retained),
                "mean_retained_evaluation": fmean(evaluation_retained),
                "simulated_feasibility": success,
                "mc_feasibility_se": math.sqrt(success * (1 - success) / replicates),
                "conditional_simulation_range": interval,
                "feasible_replicates": len(contrasts),
            }
        )
    return results
