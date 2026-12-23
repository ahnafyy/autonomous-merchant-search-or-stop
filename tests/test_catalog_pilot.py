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
