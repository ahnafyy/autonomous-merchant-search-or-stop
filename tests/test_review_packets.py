import json
from pathlib import Path

import pytest
from autonomous_shopping_optimizer.variant_evidence import variant_rows

from scripts import edition_pilot as ep
from scripts import review_packets as rp

PLAN = json.loads(Path("research/pilots/books-03.json").read_text())
E = PLAN["editions"][0]
DOMAIN = PLAN["domains"][0]


def product():
    return {
        "title": E["title"],
        "description": f"{E['author']} <b>Paperback</b> {E['isbn']} sensitive words",
        "url": f"https://{DOMAIN}/products/edition?secret=raw#fragment",
        "variants": [
            {
                "id": "variant-id",
                "sku": E["isbn"],
                "availability": {"available": True},
                "price": {"amount": 19327, "currency": "USD"},
            }
        ],
    }


def mock_collect(domain, pin, query, *, describe):
    item = product()
    rows = variant_rows(domain, [item], "2026-12-23T09:00:00Z")
    for r in rows:
        r["facts"] = describe(item, r)
    return rows, {"variants": len(rows), "status": "ok"}


def test_hidden_price_separate_and_digest(monkeypatch, tmp_path):
    monkeypatch.setattr(ep, "collect", mock_collect)
    out = tmp_path / "derived"
    plan = {**PLAN, "domains": [DOMAIN], "editions": [E]}
    assert ep.run(plan, out) == 0
    assert rp.audit(out)["rows"] == 1
    assert not (out / "editions.json").exists()
    data = (out / "identities.json").read_text()
    for value in ["19327", "sensitive words", "secret", "variant-id", "price", "available"]:
        assert value not in data
    row = json.loads(data)[0]
    assert row["facts"]["listing"] == f"https://{DOMAIN}/products/edition"
    assert row["facts"]["description_has_binding"]
    assert row["facts"]["description_has_isbn"]
    assert not row["facts"]["explicit_new"]
    assert not row["facts"]["explicit_single"]
    quotes = out / "quotes.json"
    assert json.loads(quotes.read_text())[0]["price_minor"] == 19327
    quotes.write_text("[]")
    with pytest.raises(ValueError, match="digest"):
        rp.audit(out)


def test_no_foreign_urls_or_edition_autoconfirmation():
    p = product()
    for url in [
        "https://foreign.example/products/x",
        f"https://{DOMAIN}@evil.example/products/x",
        f"https://{DOMAIN}/account",
        "https://[",
        "javascript:void(0)",
    ]:
        assert rp._listing({**p, "url": url}, DOMAIN) is None
    p["description"] += " Hardcover, 9780743273565, signed edition"
    row = variant_rows(DOMAIN, [p], "now")[0]
    facts = rp.annotate(p, row, E)
    for key in ["additional_isbn", "other_binding_in_description", "format_or_condition_warning"]:
        assert facts[key]
    row["facts"] = facts
    before = rp.split(row, E, ep.screen(row, E))[0]
    assert "decision" not in before and "candidate" not in before
    row.update(price_amount=1, available=False)
    assert rp.split(row, E, ep.screen(row, E))[0] == before


def test_duplicate_plan_or_bad_author_and_reference_fail_offline():
    with pytest.raises(ValueError, match="ineligible domain: pastforward.org"):
        ep.validate(PLAN)
    active = {**PLAN, "domains": [DOMAIN]}
    ep.validate(active)
    for replacement in (
        {"isbn": "9780743273565"},
        {"author": ""},
        {"publisher": "https://www.simonandschuster.com.evil.example"},
    ):
        with pytest.raises(ValueError):
            ep.validate({**active, "editions": [{**E, **replacement}]})


def test_third_pilot_archive():
    folder = Path("data/pilots/books-03")
    summary = json.loads((folder / "summary.json").read_text())
    assert summary["plan"] == PLAN
    assert summary["billing_usd"] is None
    assert summary["refusals"] == []
    assert all(c["status"] == "ok" for c in summary["calls"])
    pairs = {(c["domain"], c["isbn"]) for c in summary["calls"]}
    assert pairs == {(d, e["isbn"]) for d in PLAN["domains"] for e in PLAN["editions"]}
    report = rp.audit(folder)
    assert report["calls"] == report["candidates"] == report["rows"] == 25
    assert report["binding_in_title_or_option"] == 10
    assert report["links"] == 20
    assert report["explicit_new"] == report["explicit_single"] == 0
    assert len({r["packet_id"] for r in json.loads((folder / "identities.json").read_text())}) == 25


def test_structured_descriptions_and_identifiers_are_examined_but_not_stored():
    p = product()
    p["description"] = {"html": "<em>Paperback</em>"}
    v = p["variants"][0]
    v.update(
        description={"plain": E["isbn"] + " " + E["author"] + " private body"},
        barcodes=[{"type": "ISBN", "value": E["isbn"]}],
        condition=["new"],
        sku="local",
    )
    row = variant_rows(DOMAIN, [p], "now")[0]
    row["facts"] = rp.annotate(p, row, E)
    packet, details = rp.split(row, E, ep.screen(row, E))
    assert details["candidate"] and packet["flags"]["explicit_code"]
    for key in [
        "description_has_isbn",
        "description_has_binding",
        "barcode_array_present",
        "variant_description_present",
        "author_in_metadata",
        "explicit_new",
    ]:
        assert packet["facts"][key]
    assert not packet["facts"]["explicit_single"]
    assert "private body" not in json.dumps(packet)


def test_structured_pilot_archive_and_price_blind_queue():
    folder = Path("data/pilots/books-04")
    plan = json.loads(Path("research/pilots/books-04.json").read_text())
    summary = json.loads((folder / "summary.json").read_text())
    assert summary["plan"] == plan
    assert summary["billing_usd"] is None and not summary["refusals"]
    assert all(c["status"] == "ok" for c in summary["calls"])
    assert {(c["domain"], c["isbn"]) for c in summary["calls"]} == {
        (d, e["isbn"]) for d in plan["domains"] for e in plan["editions"]
    }
    report = rp.audit(folder)
    assert report["calls"] == report["rows"] == report["candidates"] == 12
    assert report["descriptions"] == 12 and report["explicit_codes"] == 0
    packets = json.loads((folder / "identities.json").read_text())
    queue = rp.review_queue(packets)
    assert len(queue) == 12
    assert all("condition" in q["check"] and "quantity" in q["check"] for q in queue.values())
    assert all(
        "author" not in q["check"] and q["status"] == "needs_evidence" for q in queue.values()
    )
    for e in plan["editions"]:
        assert (
            len(
                {
                    q["domain"]
                    for q in queue.values()
                    if q["edition"] == e["isbn"] and "binding" not in q["check"]
                }
            )
            == 3
        )
    with pytest.raises(ValueError, match="duplicate"):
        rp.review_queue(packets[:1] * 2)
    packets[0]["facts"]["explicit_new"] = True
    with pytest.raises(ValueError, match="altered"):
        rp.review_queue(packets)


def test_targeted_archive_keeps_title_condition_separate_from_variant_condition():
    folder = Path("data/pilots/books-05")
    report = rp.audit(folder)
    assert report["calls"] == report["rows"] == 4
    assert report["candidates"] == 3
    assert report["explicit_new"] == report["explicit_single"] == 0
    packets = json.loads((folder / "identities.json").read_text())
    quotes = json.loads((folder / "quotes.json").read_text())
    labeled = [p for p in packets if p["facts"]["new_in_title_label"]]
    assert len(labeled) == 1
    assert labeled[0]["domain"] == "ergodebooks.com"
    assert not labeled[0]["flags"]["sku_equals_isbn"]
    assert not next(q for q in quotes if q["packet_id"] == labeled[0]["packet_id"])["candidate"]
    assert all(p["comparison"]["version"] == 1 for p in packets)


def test_variant_attribute_provenance_is_bound_without_disclosing_values():
    p = product()
    v = p["variants"][0]
    v["metadata"] = {"items_per_pack": "1", "unused": "sensitive words"}
    v["options"] = [{"name": "Item condition", "label": " New "}]
    p["condition"] = ["new"]

    def packet():
        row = variant_rows(DOMAIN, [p], "now")[0]
        row["facts"] = rp.annotate(p, row, E)
        return rp.split(row, E, ep.screen(row, E))[0]

    before = packet()
    facts = before["facts"]
    assert facts["explicit_new"] and facts["explicit_single"]
    assert facts["attribute_sources"] == [
        "product.condition",
        "variant.metadata.items_per_pack",
        "variant.options.item_condition.label",
    ]
    assert "sensitive words" not in json.dumps(before)
    review = rp.review_queue([before])[before["packet_id"]]
    assert review["status"] == "needs_evidence"
    assert "company" in review["check"]
    v["metadata"].pop("items_per_pack")
    v["pack_quantity"] = 1
    assert before["fingerprint"] != packet()["fingerprint"]
    p["condition"] = "used"
    changed = packet()
    assert not changed["facts"]["explicit_new"]
    assert rp.review_queue([changed])[changed["packet_id"]]["status"].startswith("conflicting")


def test_listing_suffix_and_curly_apostrophe_preserve_edition_checks():
    edition = json.loads(Path("research/pilots/books-06.json").read_text())["editions"][1]
    item = product()
    item["title"] = "Mom’s Story Guided Memory Journal"
    item["variants"][0]["sku"] = edition["isbn"]
    (row,) = variant_rows(DOMAIN, [item], "2026-12-25T01:00:00Z")
    assert ep.screen(row, edition)["candidate"]
    assert not ep.screen({**row, "merchant_sku": "other"}, edition)["candidate"]
    assert not ep.screen({**row, "title": "Mom’s Story Paperback"}, edition)["candidate"]
    assert not ep.screen({**row, "title": "Mom’s Storybook"}, edition)["candidate"]


def test_additional_publishers_are_pinned_to_individual_print_editions():
    anchors = json.loads(Path("research/edition-references.json").read_text())["editions"]
    plan = {"purpose": rp.PURPOSE, "id": "books-99", "editions": anchors}
    rp.check_plan(plan, root=Path("tests"))
    for change in (
        {"isbn": "9781836392347"},
        {"title": "Other"},
        {"author": "Other"},
        {"format": "paperback"},
        {"publisher": "https://www.simonandschuster.com/"},
        {"publisher": anchors[0]["publisher"]},
        {"publisher": anchors[1]["publisher"] + "?other"},
    ):
        with pytest.raises(ValueError, match="pinned reference"):
            rp.check_plan({**plan, "editions": [{**anchors[1], **change}]}, root=Path("tests"))
