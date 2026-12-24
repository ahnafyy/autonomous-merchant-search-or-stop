import hashlib
import json
from pathlib import Path

import pytest
from autonomous_shopping_optimizer.variant_evidence import gtin

from scripts.locked_reviewed_analysis import run_locked


def write(path, value):
    raw = json.dumps(value, sort_keys=True).encode()
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


@pytest.fixture
def fixture(tmp_path):
    def key(i):
        first = f"99999999999{i}"
        barcode = next(first + str(k) for k in range(10) if gtin(first + str(k)))
        return "review:gtin14:0" + barcode

    def deck(i, day):
        product = key(i)
        return {
            "deck_id": f"{product}@{day}::reviewed-v2",
            "product_id": product,
            "option_key": product,
            "title": None,
            "cards": [
                {
                    "seller_id": "seller" + str(j),
                    "company_id": "owner" + str(j),
                    "variant_id": product,
                    "currency": "USD",
                    "price_minor": 1000,
                }
                for j in range(3)
            ],
        }

    c = tmp_path / "calibration.json"
    e = tmp_path / "evaluation.json"
    lock_path = tmp_path / "lock.json"
    calibration = [deck(i, "2027-01-20") for i in (0, 1)]
    evaluation = {
        "decks": [deck(i, "2027-01-24") for i in (2, 3)],
        "accepted_products": [key(2), key(3)],
        "exclusions": {key(4): "only two independent sellers"},
    }
    lock = {
        "version": 1,
        "phase": "locked",
        "frozen_at": "2027-01-22T08:00:00+00:00",
        "evaluation_window": ["2027-01-23T00:00:00Z", "2027-02-23T00:00:00Z"],
        "evaluation_attempted_products": [key(i) for i in (2, 3, 4)],
        "calibration_products": [key(0), key(1)],
        "calibration_sha256": write(c, calibration),
        "exploratory_exclusions": [key(5)],
        "minimum_verified_products": 2,
        "minimum_relevant_difference": 0.10,
        "primary_objective": "usd",
        "primary_schedule": {"per_call": 5, "wait_per_round": 0, "width": 1},
        "permutations": 4,
        "maximum_reveals": 4,
        "seed": 10,
        "refits": 40,
    }

    def run(*, digest=None):
        write(e, evaluation)
        recorded = write(lock_path, lock)
        return run_locked(
            lock_path,
            lock_sha256=digest if digest is not None else recorded,
            calibration_file=c,
            evaluation_file=e,
            pilot_plans=Path("research/pilots"),
        )

    return lock, evaluation, c, run


def test_valid_lock_reports_attempted_and_retained(fixture):
    _, _, _, run = fixture
    output = run()
    assert output["attempted_evaluation_products"] == 3
    assert output["accepted_evaluation_products"] == 2
    assert output["primary"]["pointwise_interval"] == [0, 0]
    assert len(output["owner_sensitivity"]) == 3


def test_rejects_tampered_inputs_and_unexplained_missing_attempts(fixture):
    _, bundle, calibration, run = fixture
    with pytest.raises(ValueError, match="lock digest"):
        run(digest="incorrect")
    old = bundle["exclusions"].copy()
    bundle["exclusions"].clear()
    with pytest.raises(ValueError, match="every attempted product"):
        run()
    bundle["exclusions"] = old
    calibration.write_text("[]")
    with pytest.raises(ValueError, match="calibration digest"):
        run()


def test_pilot_cannot_be_given_a_new_identifier_namespace(fixture):
    lock, _, _, run = fixture
    lock["evaluation_attempted_products"][-1] = "review:gtin14:09780140280197"
    with pytest.raises(ValueError, match="feasibility-only"):
        run()


def test_rejects_post_hoc_and_outside_window(fixture):
    lock, evaluation, _, run = fixture
    old = lock["frozen_at"]
    lock["frozen_at"] = "2027-01-25T08:00:00Z"
    with pytest.raises(ValueError, match="future window"):
        run()
    lock["frozen_at"] = old
    evaluation["decks"][0]["deck_id"] = evaluation["decks"][0]["deck_id"].replace(
        "2027-01-24", "2027-02-23"
    )
    with pytest.raises(ValueError, match="frozen timing"):
        run()
