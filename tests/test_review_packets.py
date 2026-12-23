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
    ep.validate(PLAN)
    for replacement in (
        {"isbn": "9780743273565"},
        {"author": ""},
        {"publisher": "https://www.simonandschuster.com.evil.example"},
    ):
        with pytest.raises(ValueError):
            ep.validate({**PLAN, "editions": [{**E, **replacement}]})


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
