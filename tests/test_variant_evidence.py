from copy import deepcopy

import pytest
from autonomous_shopping_optimizer.ucp_pandora import build_reviewed_decks, build_ucp_panel_decks
from autonomous_shopping_optimizer.variant_evidence import (
    fingerprint,
    gtin,
    match_offers,
    unique_rows,
    variant_rows,
)

from scripts import deep_isbn_scan as scan

STAMP = "2026-12-23T13:00:00+00:00"
BARCODE = "036000291452"


def product():
    return {
        "id": "book",
        "title": "Test book",
        "price_range": {"min": {"amount": 1}},
        "variants": [
            {
                "id": "v1",
                "sku": "11734",
                "barcode": BARCODE,
                "price": {"amount": 999, "currency": "USD"},
                "availability": {"available": True},
                "options": [{"name": "Cover", "label": "Hardback"}],
            }
        ],
    }


def sample():
    return [variant_rows(d, [product()], STAMP)[0] for d in ["a.example", "b.example", "c.example"]]


def test_scanner_reads_each_variant_price(monkeypatch):
    p = product()
    v = p["variants"][0]
    p["variants"] += [
        dict(v, id="v2", price={"amount": 111, "currency": "USD"}),
        dict(v, id="v3", price=None),
    ]
    monkeypatch.setattr(scan, "search_catalog_page", lambda *a, **k: ([p], None, False))
    rows, status = scan.deep_scan_domain(
        "a.example", "mock", max_pages=1, page_size=2, delay_seconds=0
    )
    assert status == "ok"
    assert [r["price_amount"] for r in rows] == [999, 111, None]
    assert not unique_rows(rows)


def test_local_skus_do_not_identify_products():
    rows = []
    for d, title in zip("abc", ["Bangle", "Lens", "Dog crate"], strict=True):
        p = product()
        p["title"] = title
        del p["variants"][0]["barcode"]
        rows.extend(variant_rows(d + ".example", [p], STAMP))
    assert len({r["sku"] for r in rows}) == 3
    assert match_offers(rows)[0] == {}
    assert gtin(BARCODE) == gtin("00" + BARCODE) == "00036000291452"
    assert not gtin("036000291451")
    assert not gtin("000000000000")
    assert not gtin(36000291452)


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("price_amount", False),
        ("price_amount", -1),
        ("price_currency", "CAD"),
        ("title", "E-Gift Card"),
        ("condition", "used"),
        ("available", None),
        ("available", False),
        ("identifier_conflict", True),
        ("pack", 5),
        ("options", []),
        ("price_source", "price_range.min"),
    ],
)
def test_invalid_and_conflicting_rows_do_not_make_a_deck(key, value):
    rows = sample()
    rows[1][key] = value
    assert not match_offers(rows)[0]


def test_review_required_and_bound_to_variant():
    rows = sample()
    assert len(match_offers(rows)[0]) == 1
    companies = {r["domain"]: r["domain"] for r in rows}
    approved = {
        fingerprint(r): {
            "key": "test-book",
            "decision": "match",
            "evidence": "fixture",
            "review_id": "fixture",
            "company_id": r["domain"],
            "company_evidence": "fixture",
            "condition": "new",
            "condition_evidence": "fixture",
            "pack": 1,
            "pack_evidence": "fixture",
            "option_evidence": "fixture",
        }
        for r in rows
    }

    def build(reviews):
        return build_reviewed_decks(
            rows, observation_date=STAMP[:10], reviews=reviews, companies=companies
        )

    assert not build({}).decks
    for field in (
        "review_id",
        "company_id",
        "company_evidence",
        "condition_evidence",
        "pack_evidence",
        "option_evidence",
        "condition",
        "pack",
    ):
        incomplete = deepcopy(approved)
        del incomplete[fingerprint(rows[0])][field]
        assert not build(incomplete).decks
    rows[0]["price_amount"] = 200
    assert build(approved).decks[0].cards[0].price_minor == 200
    companies["b.example"] = "a.example"
    shared = deepcopy(approved)
    shared[fingerprint(rows[1])]["company_id"] = "a.example"
    assert not build(shared).decks
    companies["b.example"] = "b.example"
    rows[0]["title"] = "A different title"
    assert not build(approved).decks
    with pytest.raises(ValueError):
        build_reviewed_decks(
            rows, observation_date="2026-12-24", reviews=approved, companies=companies
        )


def test_conflicting_barcode_and_legacy_isolation(tmp_path):
    p = deepcopy(product())
    p["variants"][0]["gtin"] = "4006381333931"
    assert variant_rows("a.example", [p], STAMP)[0]["identifier_conflict"]
    path = tmp_path / "observations.jsonl"
    path.write_text('{"schema_version": 2}\n')
    with pytest.raises(ValueError, match="reviewed"):
        build_ucp_panel_decks(path, observation_date=STAMP[:10])


def test_nested_catalog_codes_normalize_without_promoting_ambiguous_ids():
    p = product()
    v = p["variants"][0]
    v.pop("barcode")
    v["barcodes"] = [{"type": "UPC", "value": BARCODE}, {"type": "GTIN", "value": gtin(BARCODE)}]
    assert variant_rows("a.example", [p], STAMP)[0]["gtin"] == gtin(BARCODE)
    for malformed in (
        None,
        "foo",
        True,
        [{}],
        ["bad"],
        [{"type": "ISBN", "value": "4006381333931"}],
        [{"type": "UPC", "value": "036000291451"}],
        [{"type": "EAN", "value": "4006381333931"}, {"type": "UPC", "value": BARCODE}],
    ):
        v["barcodes"] = malformed
        row = variant_rows("a.example", [p], STAMP)[0]
        assert row["identifier_conflict"] and not row["gtin"]


def test_unit_and_condition_labels():
    from autonomous_shopping_optimizer.variant_evidence import reject

    p = product()
    v = p["variants"][0]
    v["quantity_unit"] = {"unit": "C62", "scale": 0, "increment": 1}
    v["condition"] = ["new"]

    def row():
        return variant_rows("a.example", [p], STAMP)[0]

    assert row()["condition"] == "new" and reject(row()) is None
    for labels in (["refurbished"], ["new", "secondhand"], [], ["unfamiliar"], False):
        v["condition"] = labels
        assert reject(row()) == "condition"
    del v["condition"]
    assert row()["condition"] == ""
    for unit in [{"unit": "KGM"}, {"unit": "C62", "scale": 1}, {"unit": "C62", "increment": 2}]:
        v["quantity_unit"] = unit
        assert reject(row()) == "non_unit_or_unknown_basis"


@pytest.mark.parametrize(
    ("parent", "variant", "reason"),
    [
        ({"condition": "used"}, {"condition": "new"}, "condition"),
        ({"sale_basis": "weight"}, {"sale_basis": "each"}, "non_unit_or_unknown_basis"),
        (
            {"quantity_unit": {"unit": "KGM"}},
            {"quantity_unit": {"unit": "C62"}},
            "non_unit_or_unknown_basis",
        ),
        ({"metadata": {"item_condition": "like new"}}, {"condition": ["new"]}, "condition"),
        ({"pack_quantity": 6}, {"metadata": {"items_per_pack": "1"}}, "unresolved_pack"),
        ({}, {"pack_quantity": True}, "unresolved_pack"),
        ({}, {"metadata": {"items_per_pack": "1-2"}}, "unresolved_pack"),
        ({}, {"metadata": {"pack_quantity": 1.0}}, "unresolved_pack"),
        (
            {},
            {"options": [{"name": "Item condition", "label": "new", "value": "used"}]},
            "condition",
        ),
        (
            {},
            {"pack_quantity": 1, "options": [{"name": "Items per pack", "label": "5"}]},
            "unresolved_pack",
        ),
    ],
)
def test_attribute_conflicts_are_not_overridden(parent, variant, reason):
    from autonomous_shopping_optimizer.variant_evidence import reject

    p = {**product(), **parent}
    p["variants"][0].update(variant)
    row = variant_rows("a.example", [p], STAMP)[0]
    assert reject(row) == reason


def test_sale_unit_and_product_option_menu_do_not_establish_single_copy():
    p = product()
    p["options"] = [{"name": "Condition", "label": "new"}]
    v = p["variants"][0]
    v["quantity_unit"] = {"unit": "C62"}
    v["metadata"] = {"quantity": 1, "inventory_quantity": 1, "pack_size": "single"}
    row = variant_rows("a.example", [p], STAMP)[0]
    assert row["pack"] is None and row["condition"] == ""
    assert not row["attribute_sources"]
