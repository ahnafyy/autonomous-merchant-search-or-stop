import json
from urllib.error import HTTPError

import pytest

from scripts import catalog_pilot as p


def test_no_raw_responses_and_no_network_without_current_declaration(monkeypatch, tmp_path):
    pin = "https://example.myshopify.com/api/ucp/mcp"
    calls = []

    def mock(url, body=None):
        calls.append(url)
        if body is None:
            return {
                "ucp": {
                    "services": {"dev.ucp.shopping": [{"endpoint": pin, "transport": "mcp"}]},
                    "capabilities": {p.CAP: [{"version": "2026-04-08"}]},
                }
            }
        assert json.loads(body)["params"]["name"] == "search_catalog"
        return {
            "result": {
                "structuredContent": {
                    "products": [
                        {
                            "title": "example-private",
                            "variants": [
                                {"id": "v1", "price": {"amount": 1999, "currency": "USD"}}
                            ],
                        }
                    ]
                }
            }
        }

    monkeypatch.setattr(p, "request", mock)
    monkeypatch.setattr(p.time, "sleep", lambda _: None)
    out = tmp_path / "pilot"
    metrics = p.run({"query": "test"}, {"a.example": pin}, out)
    assert metrics["variant_count"] == 1
    assert "example-private" not in (out / "measurements.json").read_text()
    with pytest.raises(FileExistsError):
        p.run({"query": "test"}, {"a.example": pin}, out)
    assert p.collect("a.example", "different", "test")[1]["status"] == "changed_transport"
    assert len(calls) == 3
    monkeypatch.setattr(p, "request", lambda url: {"ucp": {}})
    assert p.collect("a.example", pin, "test")[1]["status"] == "missing_search_capability"


def test_refusal_and_denylist(monkeypatch, tmp_path):
    def refused(url):
        raise HTTPError(url, 429, "no", {}, None)

    monkeypatch.setattr(p, "request", refused)
    pin = "https://example.myshopify.com/api/ucp/mcp"
    m = p.run({"query": "test"}, {"a.example": pin}, tmp_path / "pilot")
    assert m["refusals"] == ["a.example", "example.myshopify.com"]
    assert m["variant_count"] == 0
    with pytest.raises(ValueError):
        p.preflight({"domains": ["not-in-inventory.example"]})


def test_publisher_anchor_is_required():
    from autonomous_shopping_optimizer.variant_evidence import variant_rows

    from scripts.edition_pilot import screen

    edition = {"isbn": "9780743273565", "title": "The Great Gatsby", "format": "paperback"}
    v = {
        "sku": edition["isbn"],
        "id": "v",
        "availability": {"available": True},
        "price": {"currency": "USD", "amount": 1200},
    }
    p = {"title": "The Great Gatsby", "variants": [v]}
    row = variant_rows("store.example", [p], "2026-12-23T00:00:00Z")[0]
    assert screen(row, edition)["candidate"]
    assert not screen(dict(row, merchant_sku="11734"), edition)["candidate"]
    for title in ("A different edition", "The Great Gatsby Hardcover", "The Great Gatsby Workbook"):
        assert not screen(dict(row, title=title), edition)["candidate"]
