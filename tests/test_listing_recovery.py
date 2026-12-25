import json
from pathlib import Path

from autonomous_shopping_optimizer.identity_audit import split_pilot
from autonomous_shopping_optimizer.variant_evidence import gtin

from scripts.listing_recovery import index, isbn_pairs
from scripts.reduce_recovery import SOURCE

ISBN = "9781950968312"


def test_pair_survives_unrelated_listing_without_accepting_alias_or_ambiguous_store():
    pins = {"a": "pin1", "b": "pin2", "c": "pin3", "alias": "pin1"}
    rows = [
        {"sku": ISBN, "title": title, "domain": domain}
        for domain, title in [
            ("a", "Around Our Table"),
            ("b", "Around Our Table Recipe Binder"),
            ("c", "Garden Tools"),
            ("alias", "Around Our Table"),
            ("alias", "Completely different"),
            ("excluded", "Around Our Table"),
        ]
    ]
    titles, counts = index(rows, pins)
    assert counts == {0: 0, 3: 1}
    assert list(isbn_pairs(titles, pins, set())) == [(ISBN, "a", "b", False)]
    assert not list(isbn_pairs(titles, pins, {gtin(ISBN)}))
    assert not list(isbn_pairs(titles, {**pins, "b": "pin1"}, set()))


def test_recovery_plan_and_reduced_archive():
    folder = Path("data/pilots/books-06")
    summary = json.loads((folder / "summary.json").read_text())
    assert summary["source_summary_sha256"] == SOURCE
    assert sorted(summary["candidates_by_isbn"].values()) == [4, 5]
    for name in ("quotes", "identities"):
        for row in json.loads((folder / (name + ".json")).read_text()):
            assert not {"listing", "price_minor", "title", "fingerprint"} & row.keys()
    result = split_pilot(folder)
    assert result["calls"] == result["success"] == 10
    assert result["variants"] == 11
    assert result["candidates"] == 9
    assert result["median_ms"] == 304.24
    assert result["with_binding"] == 2
    assert result["refusals"] == result["both"] == 0


def test_standalone_recount_rejects_changed_candidate_total():
    import pytest

    from scripts.track_a_draft import configuration
    from scripts.verify_historical import verify_split_runs

    spec = configuration()
    verify_split_runs(spec, Path("."))
    spec["reconstruction_checks"]["identity_audit"]["split_pilots"]["books-06"]["candidates"] -= 1
    with pytest.raises(ValueError, match="summary differs"):
        verify_split_runs(spec, Path("."))
