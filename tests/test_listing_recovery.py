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


def test_operator_veto_precedes_requests_and_overrides_distinct_company_labels():
    from collections import Counter

    import pytest
    from autonomous_shopping_optimizer.variant_evidence import operator_key, resolve_groups

    from scripts.catalog_pilot import preflight

    a, b = "islandrecords.com", "shop.udiscovermusic.com"
    assert operator_key("WWW.IslandRecords.com.") == operator_key(b)
    assert operator_key(a) != operator_key("islandrecords.com.example")
    with pytest.raises(ValueError, match="ineligible domain"):
        preflight({"domains": [a, b]})
    group = {a: {"same title"}, b: {"same title"}}
    assert not list(isbn_pairs({ISBN: group}, {a: "x", b: "y"}, set()))
    records = [{"domain": d, "company_id": d} for d in (a, b, "third.example")]
    output, reasons = resolve_groups({"book": records}, Counter())
    assert not output and reasons["duplicate_company_or_variant"] == 3


def test_refused_transport_blocks_shared_operator_without_linking_unrelated_stores(tmp_path):
    import pytest

    from scripts.catalog_pilot import preflight

    data = tmp_path / "ucp"
    data.mkdir()
    names = ["store.oliviarodrigo.com", "store.sabrinacarpenter.com", "other.example"]
    rows = [
        {"domain": d, "mcp_endpoint": f"https://store{i}.myshopify.com/api/ucp/mcp"}
        for i, d in enumerate(names)
    ]
    settings = {
        "permission_status": "verified",
        "read_operation": "search_catalog",
        "side_effect_free": True,
        "exact_product_lookup": True,
        "rate_limit_per_minute": 30,
    }
    (data / "inventory-declared-capability-2026-08-02.json").write_text(
        json.dumps({"endpoints": [dict(settings, merchant_id=d) for d in names]})
    )
    (data / "gtin-scan-2026-08-02.json").write_text(json.dumps({"domains": rows}))
    (data / "crawler-denylist.txt").write_text("store1.myshopify.com\n")
    with pytest.raises(ValueError, match="ineligible domain"):
        preflight({"domains": [names[0]]}, data)
    assert preflight({"domains": [names[2]]}, data) == {names[2]: rows[2]["mcp_endpoint"]}


def test_split_rejects_operator_relabeling_across_dates_or_within_a_deck():
    from dataclasses import replace

    import pytest
    from autonomous_shopping_optimizer.prospective import validate_split
    from autonomous_shopping_optimizer.replay import SellerCard, SellerDeck

    def deck(i, sellers):
        name = f"review:{i}"
        cards = tuple(SellerCard(d, str(j), "v", 100, "USD") for j, d in enumerate(sellers))
        return SellerDeck(f"{name}@2026-01-0{i}::reviewed-v2", name, None, name, cards)

    a = deck(1, ["islandrecords.com", "second.example", "third.example"])
    b = deck(2, ["shop.udiscovermusic.com", "fourth.example", "fifth.example"])
    validate_split([a], [b])
    with pytest.raises(ValueError, match="inconsistent owner"):
        validate_split([a], [replace(b, cards=(replace(b.cards[0], company_id="x"), *b.cards[1:]))])
    with pytest.raises(ValueError, match="repeated operator"):
        validate_split([a], [deck(2, ["islandrecords.com", "store.oliviarodrigo.com", "third"])])
