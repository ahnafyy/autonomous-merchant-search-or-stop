import hashlib
import json
import shutil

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

    plans = tmp_path / "pilot-plans"
    shutil.copytree("research/pilots", plans)
    c = tmp_path / "calibration.json"
    e = tmp_path / "evaluation.json"
    lock_path = tmp_path / "lock.json"
    calibration = [deck(i, "2026-01-20") for i in (0, 1)]
    evaluation = {
        "decks": [deck(2, "2026-01-23"), deck(3, "2026-02-21")],
        "missing_product_days": [
            {"product_id": key(4), "date": "2026-02-03", "reason": "insufficient_sellers"}
        ],
        "accepted_products": [key(2), key(3)],
        "exclusions": {key(4): "only two independent sellers"},
    }
    lock = {
        "version": 3,
        "product_dates": {key(2): ["2026-01-23"], key(3): ["2026-02-21"], key(4): ["2026-02-03"]},
        "minimum_observed_dates": 2,
        "phase": "locked",
        "pilot_plan_sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in plans.glob("books-*.json")
        },
        "secondary_comparisons": {
            "normalized": {
                "objective": "normalized",
                "schedule": {"per_call": 5, "wait_per_round": 0, "width": 1},
            },
            "paired_batches": {
                "objective": "usd",
                "schedule": {"per_call": 5, "wait_per_round": 2, "width": 2},
            },
        },
        "frozen_at": "2026-01-22T08:00:00+00:00",
        "evaluation_window": ["2026-01-23T00:00:00Z", "2026-02-23T00:00:00Z"],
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

    def run(*, digest=None, pilot_plans=plans):
        write(e, evaluation)
        recorded = write(lock_path, lock)
        return run_locked(
            lock_path,
            lock_sha256=digest if digest is not None else recorded,
            calibration_file=c,
            evaluation_file=e,
            pilot_plans=pilot_plans,
        )

    return lock, evaluation, c, run


def test_valid_lock_reports_attempted_and_retained(fixture):
    _, _, _, run = fixture
    output = run()
    assert output["attempted_evaluation_products"] == 3
    assert output["accepted_evaluation_products"] == 2
    assert output["primary"]["pointwise_interval"] == [0, 0]
    assert len(output["owner_sensitivity"]) == 3
    assert output["observation_window_days"] == 31
    assert output["observed_evaluation_days"] == 2
    assert output["coverage"]["observed_span_days"] == 30
    assert output["coverage"]["missing_by_reason"] == {"insufficient_sellers": 1}
    assert output["coverage"]["by_date"]["2026-02-03"] == {"scheduled": 1, "observed": 0}
    assert output["secondary"]["normalized"]["objective"] == "normalized"
    batched = output["secondary"]["paired_batches"]
    assert batched["schedule"]["width"] == 2
    assert batched["arms"]["first"]["calls"] == 1
    assert batched["arms"]["scale_aware"]["calls"] == 2
    assert batched["original_serial"] is None
    assert set(output["cross_schedule"]) == {"paired_batches"}
    assert output["cross_schedule"]["paired_batches"]["difference"] == pytest.approx(0.07)
    assert output["cross_schedule"]["paired_batches"]["pointwise_interval"] == pytest.approx(
        [0.07, 0.07]
    )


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
    lock["frozen_at"] = "2026-01-25T08:00:00Z"
    with pytest.raises(ValueError, match="future window"):
        run()
    lock["frozen_at"] = old
    evaluation["decks"][0]["deck_id"] = evaluation["decks"][0]["deck_id"].replace(
        "2026-01-23", "2026-02-23"
    )
    with pytest.raises(ValueError, match="frozen timing"):
        run()


def test_archived_pilot_manifest_requires_baselines_and_exact_bytes(fixture, tmp_path):
    lock, _, _, run = fixture
    plans = tmp_path / "pilot-plans"
    newest = plans / "books-05.json"
    raw = newest.read_bytes()
    newest.unlink()
    with pytest.raises(ValueError, match="frozen manifest"):
        run()
    newest.write_bytes(raw + b" ")
    with pytest.raises(ValueError, match="pilot plan digest"):
        run()
    del lock["pilot_plan_sha256"][newest.name]
    newest.unlink()
    with pytest.raises(ValueError, match="all baseline"):
        run()


def test_open_window_and_duplicate_secondary_are_rejected(fixture):
    lock, _, _, run = fixture
    lock["evaluation_window"][-1] = "2100-02-23T00:00:00Z"
    with pytest.raises(ValueError, match="still open"):
        run()
    lock["evaluation_window"][-1] = "2026-02-23T00:00:00Z"
    lock["secondary_comparisons"]["another"] = {
        "objective": lock["primary_objective"],
        "schedule": lock["primary_schedule"],
    }
    with pytest.raises(ValueError, match="duplicate comparison"):
        run()


def test_short_window_and_sparse_date_sensitivity(fixture):
    lock, _, _, run = fixture
    lock["evaluation_window"][-1] = "2026-02-21T00:00:00Z"
    with pytest.raises(ValueError, match="30 calendar days"):
        run()
    lock["evaluation_window"][-1] = "2026-02-22T00:00:00Z"
    report = run()
    assert report["observation_window_days"] == 30
    assert report["observed_evaluation_days"] == 2
    missing = {"groups": 0, "scale_aware_minus_fixed": None}
    sensitivity = report["evaluation_sensitivity"]
    assert set(sensitivity["omitting_date"]) == {"2026-01-23", "2026-02-21"}
    assert all(row["groups"] == 1 for row in sensitivity["omitting_date"].values())
    assert sensitivity["by_owner_count"]["four_or_more"] == missing


def test_calendar_rejects_short_spans_even_after_window_closes(fixture):
    lock, bundle, _, run = fixture
    item = bundle["decks"][1]
    item["deck_id"] = item["deck_id"].replace("2026-02-21", "2026-02-20")
    with pytest.raises(ValueError, match="unscheduled"):
        run()
    lock["product_dates"][item["product_id"]] = ["2026-02-20"]
    with pytest.raises(ValueError, match="observed calendar coverage"):
        run()


def test_calendar_requires_coverage_and_complete_missingness_records(fixture):
    lock, bundle, _, run = fixture
    lock["minimum_observed_dates"] = 3
    with pytest.raises(ValueError, match="observed calendar coverage"):
        run()
    lock["minimum_observed_dates"] = 2
    key = bundle["accepted_products"][0]
    lock["product_dates"][key].append("2026-02-03")
    with pytest.raises(ValueError, match="unexplained missing"):
        run()
    row = {"product_id": key, "date": "2026-02-03", "reason": "refusal"}
    bundle["missing_product_days"].append(row)
    result = run()
    assert result["coverage"]["scheduled_product_days"] == 4
    assert result["coverage"]["observed_product_days"] == 2
    assert result["coverage"]["missing_by_reason"]["refusal"] == 1
    bundle["missing_product_days"].append(row)
    with pytest.raises(ValueError, match="invalid missing"):
        run()


def test_calendar_rejects_uncontrolled_reason_and_duplicated_dates(fixture):
    lock, bundle, _, run = fixture
    bundle["missing_product_days"][0]["reason"] = "unfavorable outcome"
    with pytest.raises(ValueError, match="invalid missing"):
        run()
    key = bundle["accepted_products"][0]
    lock["product_dates"][key].append("2026-01-23")
    with pytest.raises(ValueError, match="duplicated calendar slot"):
        run()
