import json
from pathlib import Path

import pytest
from autonomous_shopping_optimizer.identity_audit import _ratio, pilot_summary

ROOT = Path(__file__).resolve().parents[1]


def test_ratio_does_not_weight_short_decks_more_heavily():
    summary = _ratio([(10, 1, 10, 25), (2, 3, 2, 10)], {"seed": 17, "resamples": 100})
    assert summary["fee"] == 3
    assert summary["exact"] == 3
    assert summary["raw_two"] - summary["raw_all"] == 6


def test_corruption_is_detected(tmp_path):
    source = ROOT / "data/pilots/books-02"
    metrics = pilot_summary(source, "editions.json")
    assert metrics["variants"] >= sum(metrics["counts"].values()) > 0
    (tmp_path / "summary.json").write_bytes((source / "summary.json").read_bytes())
    (tmp_path / "editions.json").write_text(json.dumps([]))
    with pytest.raises(ValueError, match="digest"):
        pilot_summary(tmp_path, "editions.json")


def test_reversal_matches_exhaustive_subset_search():
    from itertools import combinations, product

    from autonomous_shopping_optimizer.identity_audit import reversal

    for margins in product((-3, -1, 0, 1, 3), repeat=4):
        for allowed in product((False, True), repeat=4):
            total = sum(margins)
            indices = [i for i, flag in enumerate(allowed) if flag]
            expected = next(
                (
                    k
                    for k in range(1, len(margins))
                    for subset in combinations(indices, k)
                    if total * (total - sum(margins[i] for i in subset)) < 0
                ),
                None,
            )
            assert reversal(margins, allowed) == expected


def test_split_pilot_links_each_quote_to_the_request(tmp_path):
    import hashlib
    import shutil

    from autonomous_shopping_optimizer.identity_audit import split_pilot

    folder = tmp_path / "books-05"
    shutil.copytree(ROOT / "data/pilots/books-05", folder)
    assert split_pilot(folder)["candidates"] == 3
    summary = json.loads((folder / "summary.json").read_text())
    quotes = json.loads((folder / "quotes.json").read_bytes())
    quotes[0]["observed_at"] = quotes[-1]["observed_at"]
    raw = json.dumps(quotes).encode()
    (folder / "quotes.json").write_bytes(raw)
    summary["quotes_sha256"] = hashlib.sha256(raw).hexdigest()
    (folder / "summary.json").write_text(json.dumps(summary))
    with pytest.raises(ValueError, match="linkage"):
        split_pilot(folder)
