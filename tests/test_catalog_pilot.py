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


@pytest.mark.parametrize("filename", ["progress.json", "summary.json"])
def test_prior_refusal_covers_pinned_aliases(tmp_path, filename):
    data, prior = tmp_path / "ucp", tmp_path / "pilots" / "other"
    data.mkdir()
    prior.mkdir(parents=True)
    names = ["a.example", "b.example"]
    endpoint = "https://shared.myshopify.com/api/ucp/mcp"
    fields = {
        "permission_status": "verified",
        "read_operation": "search_catalog",
        "side_effect_free": True,
        "exact_product_lookup": True,
        "rate_limit_per_minute": 30,
    }
    (data / "inventory-declared-capability-2026-08-02.json").write_text(
        json.dumps({"endpoints": [dict(fields, merchant_id=n) for n in names]})
    )
    (data / "gtin-scan-2026-08-02.json").write_text(
        json.dumps({"domains": [{"domain": n, "mcp_endpoint": endpoint} for n in names]})
    )
    (data / "crawler-denylist.txt").write_text("")
    plan = {"domains": ["b.example"]}
    assert p.preflight(plan, data) == {"b.example": endpoint}
    (prior / filename).write_text(json.dumps({"refusals": ["A.example"]}))
    with pytest.raises(ValueError, match="ineligible"):
        p.preflight(plan, data)


def test_refusal_in_transport_success_is_redacted_and_stops_batch(tmp_path, monkeypatch):
    from scripts import edition_pilot as ep

    calls = []

    def declined(domain, pin, query, *, describe):
        calls.append(query)
        p.parse_response({"result": {"isError": True, "content": [{"text": "access denied xyz"}]}})

    monkeypatch.setattr(ep, "collect", declined)
    monkeypatch.setattr(ep, "validate", lambda _: {"a.example": "https://shared.myshopify.com"})
    out = tmp_path / "batch"
    assert ep.run({"editions": [{"isbn": "a"}, {"isbn": "b"}]}, out) == 1
    assert calls == ["a"]
    for name in ("progress", "summary"):
        raw = (out / (name + ".json")).read_text()
        assert "xyz" not in raw
        assert json.loads(raw)["refusals"] == ["a.example", "shared.myshopify.com"]
    with pytest.raises(p.CatalogRefusal):
        p.parse_response({"error": {"code": -32000, "message": "RATE_LIMITED"}})
    with pytest.raises(ValueError, match="catalog error"):
        p.parse_response({"error": {"code": -32602, "message": "invalid params"}})
    products = [{"title": "Access Denied"}]
    assert p.parse_response({"result": {"structuredContent": {"products": products}}}) == products


def test_retired_storefronts_and_pinned_transports_stay_excluded():
    denied = {
        line.split("#")[0].strip()
        for line in (p.DATA / "crawler-denylist.txt").read_text().splitlines()
    }
    for host, pin in [
        ("americanbookworm.com", None),
        ("lowplexbooks.com", None),
        ("sonsanddaughtersbooks.com", "42f227-44.myshopify.com"),
        ("pastforward.org", "without-books.myshopify.com"),
        ("magnolia.com", "magnoliamom.myshopify.com"),
        ("netrition.com", "netrition.myshopify.com"),
        ("vysn.com", "senditures.myshopify.com"),
        ("mocastore.org", "mocastore.myshopify.com"),
        ("sbmastore.net", "sbmastore.myshopify.com"),
        ("sbmashop.net", "sbmastore.myshopify.com"),
        ("theanalogstationer.com", "drrbv5-md.myshopify.com"),
        ("bigidesign.com", "bigidesign-usa.myshopify.com"),
        ("shop.courtauld.ac.uk", "the-courtauld-shop.myshopify.com"),
        ("shop.rmg.co.uk", "royal-museums-greenwich.myshopify.com"),
    ]:
        assert {host, "www." + host} <= denied
        if pin:
            assert pin in denied
        with pytest.raises(ValueError, match="ineligible domain"):
            p.preflight({"domains": [host]})


def test_both_pilots_stop_before_discovery_without_logging_a_refusal(tmp_path, monkeypatch):
    from scripts import edition_pilot as ep

    def unexpected(*args, **kwargs):
        pytest.fail("attempted network access")

    monkeypatch.setattr(p.urllib.request, "build_opener", unexpected)
    pins = {"a.example": "https://a.myshopify.com/api/ucp/mcp"}
    monkeypatch.setattr(ep, "validate", lambda _: pins)
    with pytest.raises(p.CollectionOnHold, match="Shopify Catalog"):
        p.run({"query": "test"}, pins, tmp_path / "titles")
    with pytest.raises(p.CollectionOnHold, match="Shopify Catalog"):
        ep.run({"editions": [{"isbn": "test"}]}, tmp_path / "editions")
    assert not list(tmp_path.rglob("*.json"))
