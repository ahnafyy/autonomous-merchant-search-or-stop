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
