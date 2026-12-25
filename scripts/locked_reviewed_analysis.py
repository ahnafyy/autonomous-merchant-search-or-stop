"""Validate the frozen cohort and costs before running the reviewed-policy comparison."""

from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import fields
from datetime import UTC, date, datetime
from pathlib import Path

from autonomous_shopping_optimizer.prospective import (
    Schedule,
    company_influence,
    compare_reviewed_design,
    evaluation_sensitivity,
    validate_split,
)
from autonomous_shopping_optimizer.replay import SellerCard, SellerDeck
from autonomous_shopping_optimizer.variant_evidence import gtin


def _utc(value):
    stamp = datetime.fromisoformat(value)
    if stamp.utcoffset() != UTC.utcoffset(None):
        raise ValueError("use UTC for the freeze and evaluation window")
    return stamp


def _digest(raw, expected, name):
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"{name} digest mismatch")
    return json.loads(raw)


def _catalog_code(key):
    prefix, sep, value = key.rpartition(":")
    code = gtin(value)
    if (
        sep
        and code
        and (
            (prefix == "review:isbn13" and len(value) == 13 and value.startswith(("978", "979")))
            or (prefix == "review:gtin14" and len(value) == 14)
        )
    ):
        return code
    raise ValueError("need canonical reviewed identifiers: review:isbn13 or review:gtin14")


def _deck(data):
    cards = tuple(SellerCard(**item) for item in data["cards"])
    return SellerDeck(**{**data, "cards": cards})


def _cohort(decks, products):
    if set(products) != {d.product_id for d in decks} or len(products) != len(set(products)):
        raise ValueError("observed eligible products differ from the frozen cohort")
    codes = {_catalog_code(key) for key in products}
    if len(codes) != len(products):
        raise ValueError("canonical product aliases overlap")
    return codes


BASELINE_PLANS = {f"books-{i:02}.json" for i in range(1, 7)}


def _pilot_codes(folder, expected):
    if not isinstance(expected, dict) or not expected.keys() >= BASELINE_PLANS:
        raise ValueError("pin all baseline pilot plans")
    if {path.name for path in folder.glob("books-*.json")} != set(expected):
        raise ValueError("pilot plans differ from the frozen manifest")
    codes = set()
    for name, digest in sorted(expected.items()):
        if not re.fullmatch(r"books-[0-9]{2}\.json", name):
            raise ValueError("invalid pilot plan name")
        plan = _digest((folder / name).read_bytes(), digest, "pilot plan")
        if plan["id"] != Path(name).stem:
            raise ValueError("pilot plan ID differs from filename")
        codes.update(_catalog_code("review:isbn13:" + e["isbn"]) for e in plan.get("editions", []))
    return codes


def _comparison(spec):
    if spec["objective"] not in {"usd", "normalized"}:
        raise ValueError("declare the loss objective")
    schedule = spec["schedule"]
    if set(schedule) != {f.name for f in fields(Schedule)}:
        raise ValueError("specify all schedule parameters")
    return spec["objective"], Schedule(**schedule)


def _manifest(lock, excluded_codes):
    frozen = _utc(lock["frozen_at"])
    start, end = map(_utc, lock["evaluation_window"])
    if not frozen < start < end or any(t.time() != datetime.min.time() for t in (start, end)):
        raise ValueError("evaluation requires a future window with UTC midnight boundaries")
    if datetime.now(UTC) < end:
        raise ValueError("the frozen observation window is still open")
    if (end - start).days < 30:
        raise ValueError("require at least 30 calendar days")
    planned = [_catalog_code(key) for key in lock["evaluation_attempted_products"]]
    if len(planned) != len(set(planned)) or set(planned) & excluded_codes:
        raise ValueError("duplicate and feasibility-only products are ineligible")
    target = lock["minimum_relevant_difference"]
    if type(target) not in (int, float) or not math.isfinite(target) or target <= 0:
        raise ValueError("declare a positive minimum relevant difference")
    maximum, permutations, seed = (lock[k] for k in ("maximum_reveals", "permutations", "seed"))
    minimum, refits = lock["minimum_verified_products"], lock["refits"]
    if any(type(x) is not int for x in (maximum, permutations, seed, minimum, refits)) or (
        maximum < 2 or permutations < 1 or not 2 <= minimum <= len(planned) or refits < 40
    ):
        raise ValueError("invalid randomization, replay budget or sample requirements")
    primary = _comparison(
        {"objective": lock["primary_objective"], "schedule": lock["primary_schedule"]}
    )
    secondary = {key: _comparison(spec) for key, spec in lock["secondary_comparisons"].items()}
    specs = [primary, *secondary.values()]
    if len(set(specs)) != len(specs):
        raise ValueError("duplicate comparison objective and schedule")
    if any(not re.fullmatch(r"[a-z][a-z0-9_-]*", name) or name == "primary" for name in secondary):
        raise ValueError("invalid secondary comparison name")
    return frozen, start.date(), end.date(), set(planned), primary, secondary


def run_locked(
    lock_file: Path,
    *,
    lock_sha256,
    calibration_file: Path,
    evaluation_file: Path,
    pilot_plans: Path,
):
    """Run a single fixed comparison after checking the locked inputs and complete accounting.

    Obtain lock_sha256 from the pinned commit that predates evaluation. The timestamp
    in a local file alone cannot prove when the decisions were made. A hash checks
    integrity of the calibration input, not provenance or reviewer independence.
    """
    lock = _digest(lock_file.read_bytes(), lock_sha256, "lock")
    if lock["version"] != 2 or lock["phase"] != "locked":
        raise ValueError("use the frozen version 2 study lock")
    excluded = _pilot_codes(pilot_plans, lock["pilot_plan_sha256"])
    excluded.update(_catalog_code(key) for key in lock["exploratory_exclusions"])
    frozen, start, end, planned, primary, secondary = _manifest(lock, excluded)
    calibration = [
        _deck(x)
        for x in _digest(calibration_file.read_bytes(), lock["calibration_sha256"], "calibration")
    ]
    if _cohort(calibration, lock["calibration_products"]) & (planned | excluded):
        raise ValueError("calibration overlaps the attempted evaluation or feasibility cohort")
    bundle = json.loads(evaluation_file.read_bytes())
    evaluation = [_deck(x) for x in bundle["decks"]]
    accepted = _cohort(evaluation, bundle["accepted_products"])
    exclusions = bundle["exclusions"]
    rejected = {_catalog_code(key) for key in exclusions}
    if (
        len(rejected) != len(exclusions)
        or accepted & rejected
        or accepted | rejected != planned
        or any(not isinstance(reason, str) or not reason.strip() for reason in exclusions.values())
    ):
        raise ValueError("account for every attempted product exactly once and document exclusions")
    if len(accepted) < lock["minimum_verified_products"]:
        raise ValueError("verified evaluation sample falls below the locked minimum")
    validate_split(calibration, evaluation)

    def day(deck):
        return date.fromisoformat(deck.deck_id.rsplit("@", 1)[1].split("::", 1)[0])

    if any(day(d) >= frozen.date() for d in calibration) or any(
        not start <= day(d) < end for d in evaluation
    ):
        raise ValueError("observed product-days must respect the frozen timing")
    config = {
        "maximum_reveals": lock["maximum_reveals"],
        "permutations_per_product": lock["permutations"],
        "random_seed": lock["seed"],
    }

    summaries, cross_schedule = compare_reviewed_design(
        calibration, evaluation, config, primary, secondary, refits=lock["refits"]
    )
    for name, (_, scenario_schedule) in {"primary": primary, **secondary}.items():
        summaries[name]["schedule"] = {
            f.name: getattr(scenario_schedule, f.name) for f in fields(Schedule)
        }

    objective, schedule = primary
    return {
        "lock_sha256": lock_sha256,
        "estimand": "equal-product mean paired loss, scale-aware minus calibrated fixed",
        "minimum_relevant_difference": lock["minimum_relevant_difference"],
        "attempted_evaluation_products": len(planned),
        "accepted_evaluation_products": len(accepted),
        "observation_window_days": (end - start).days,
        "observed_evaluation_days": len({day(d) for d in evaluation}),
        "primary": summaries["primary"],
        "secondary": {name: summaries[name] for name in secondary},
        "cross_schedule": cross_schedule,
        "evaluation_sensitivity": evaluation_sensitivity(
            calibration, evaluation, config, schedule, objective
        ),
        "owner_sensitivity": company_influence(
            calibration, evaluation, config, schedule, objective
        ),
    }
