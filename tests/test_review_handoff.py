import hashlib
import json
from pathlib import Path

import pytest
from autonomous_shopping_optimizer.prospective import validate_split
from autonomous_shopping_optimizer.ucp_pandora import build_reviewed_decks
from autonomous_shopping_optimizer.variant_evidence import fingerprint, variant_rows

from scripts import edition_pilot
from scripts.review_handoff import development_decks

PLAN = json.loads(Path("research/pilots/books-04.json").read_text())
DOMAINS = ["first.example", "second.example", "third.example"]
EDITION = PLAN["editions"][0]


def pin(folder):
    return hashlib.sha256((folder / "summary.json").read_bytes()).hexdigest()


def fake_batch(monkeypatch, folder, *, edit=None, change_day=False):
    originals = []

    def collect(domain, pin, query, *, describe):
        i = DOMAINS.index(domain)
        now = "2026-12-23T15:05:00Z"
        if change_day and i == 2:
            now = "2026-12-24T00:05:00Z"
        item = {
            "title": EDITION["title"] + " Hardcover",
            "description": EDITION["author"] + " " + query,
            "url": f"https://{domain}/products/example",
            "brand": "unexported brand",
            "variants": [
                {
                    "id": f"private-variant-{i}",
                    "sku": query,
                    "model": "unexported model",
                    "availability": {"available": True},
                    "options": [{"name": "cover", "label": "unexported color"}],
                    "price": {"amount": 10595 + i, "currency": "USD"},
                }
            ],
        }
        if i == 2 and edit:
            item["variants"][0].update(edit)
        rows = variant_rows(domain, [item], now)
        for r in rows:
            r["facts"] = describe(item, r)
            originals.append(r)
        return rows, {"status": "ok", "variants": len(rows), "observed_at": now}

    # Historical plans include retired stores. Exercise the packet handoff
    # against fictional endpoints without running merchant preflight or I/O.
    monkeypatch.setattr(edition_pilot, "preflight", lambda plan: dict.fromkeys(DOMAINS, "mock"))
    monkeypatch.setattr(edition_pilot, "collect", collect)
    plan = {**PLAN, "domains": DOMAINS, "editions": [EDITION]}
    assert edition_pilot.run(plan, folder) == 0
    hidden = (folder / "identities.json").read_text()
    for word in ("private-variant", "unexported", '"price"', "10595", '"available"'):
        assert word not in hidden
    packets = json.loads(hidden)
    companies = {d: f"owner-{i}" for i, d in enumerate(DOMAINS)}
    decisions = {
        p["packet_id"]: {
            "fingerprint": p["fingerprint"],
            "review_id": "fixture-" + str(i),
            "decision": "match",
            "key": "isbn13:" + p["isbn"],
            "company_id": companies[p["domain"]],
            "pack": 1,
            "condition": "new",
            "company_evidence": "fixture",
            "evidence": "fixture",
            "option_evidence": "fixture",
            "pack_evidence": "fixture",
            "condition_evidence": "fixture",
            "binding_evidence": "fixture",
            "author_evidence": "fixture",
            "identifier_evidence": "fixture",
        }
        for i, p in enumerate(packets)
    }
    return originals, {
        "summary_sha256": pin(folder),
        "decisions": decisions,
        "companies": companies,
    }


def test_development_matches_raw_pipeline_and_cannot_be_scored(monkeypatch, tmp_path):
    folder = tmp_path / "batch"
    raw, kwargs = fake_batch(monkeypatch, folder)
    decisions = kwargs["decisions"]
    raw_reviews = {d["fingerprint"]: d for d in decisions.values()}
    assert set(raw_reviews) == {fingerprint(r) for r in raw}
    baseline = build_reviewed_decks(
        raw, observation_date="2026-12-23", companies=kwargs["companies"], reviews=raw_reviews
    )
    result = development_decks(folder, **kwargs)
    assert result.input_rows == 3
    assert len(result.decks) == len(baseline.decks) == 1
    assert not result.exclusion_counts

    def cards(deck):
        return [(c.seller_id, c.company_id, c.price_minor) for c in deck.cards]

    assert cards(result.decks[0]) == cards(baseline.decks[0])
    with pytest.raises(ValueError, match="reviewed USD"):
        validate_split(list(result.decks), list(baseline.decks))
    first, second, third = decisions.values()
    first["decision"] = "unresolved"
    assert development_decks(folder, **kwargs).exclusion_counts == {
        "unresolved": 1,
        "insufficient_sellers": 2,
    }
    first["decision"] = "match"
    first["company_id"] = second["company_id"]
    kwargs["companies"][DOMAINS[0]] = second["company_id"]
    assert development_decks(folder, **kwargs).exclusion_counts == {
        "duplicate_company_or_variant": 3
    }
    third["fingerprint"] = second["fingerprint"]
    with pytest.raises(ValueError, match="binding"):
        development_decks(folder, **kwargs)
    decisions.popitem()
    with pytest.raises(ValueError, match="every decision"):
        development_decks(folder, **kwargs)
    kwargs["summary_sha256"] = "wrong"
    with pytest.raises(ValueError, match="digest"):
        development_decks(folder, **kwargs)


@pytest.mark.parametrize(
    ("edit", "reason"),
    [
        ({"pack_quantity": 2}, "identity_conflict"),
        ({"condition": "new", "metadata": {"item_condition": "used"}}, "identity_conflict"),
        ({"pack_quantity": 1, "metadata": {"items_per_pack": 2}}, "identity_conflict"),
        ({"condition": ["used"]}, "identity_conflict"),
        ({"model": "different edition"}, "attribute_conflict"),
        ({"options": []}, "attribute_conflict"),
        ({"availability": {"available": False}}, "ineligible_quote"),
        ({"price": {"amount": 100, "currency": "CAD"}}, "ineligible_quote"),
    ],
)
def test_conflicts_and_failed_quotes_do_not_create_a_deck(monkeypatch, tmp_path, edit, reason):
    folder = tmp_path / "batch"
    _, kwargs = fake_batch(monkeypatch, folder, edit=edit)
    result = development_decks(folder, **kwargs)
    assert not result.decks
    assert result.exclusion_counts[reason] >= 1
    assert sum(result.exclusion_counts.values()) == 3


def test_no_backfilling_and_no_cross_date_or_missing_evidence(monkeypatch, tmp_path):
    for name in ("books-03", "books-04"):
        path = Path("data/pilots") / name
        with pytest.raises(ValueError, match="legacy"):
            development_decks(path, summary_sha256=pin(path), decisions={}, companies={})
    folder = tmp_path / "batch"
    _, kwargs = fake_batch(monkeypatch, folder)
    first = next(iter(kwargs["decisions"].values()))
    for field in (
        "pack_evidence",
        "option_evidence",
        "company_evidence",
        "condition_evidence",
        "binding_evidence",
        "identifier_evidence",
        "author_evidence",
        "key",
    ):
        before = first.pop(field)
        assert development_decks(folder, **kwargs).exclusion_counts["missing_evidence"] == 1
        first[field] = before
    folder = tmp_path / "other"
    _, kwargs = fake_batch(monkeypatch, folder, change_day=True)
    with pytest.raises(ValueError, match="dates"):
        development_decks(folder, **kwargs)
