import hashlib
import json

import pytest

from scripts.verify_historical import least, verify_inputs


def test_strict_sign_reversal_requires_more_than_a_tie():
    assert least([4, -1, 1], [True, True, True]) == 2
    assert least([-4, 1, -1], [True, True, False]) is None
    assert least([3, -3], [True, True]) is None
    assert least([1, 2], [True, True]) is None


def test_missing_or_changed_replication_input_stops_before_scoring(tmp_path):
    from scripts.track_a_draft import configuration

    study = json.loads(json.dumps(configuration()))
    first = sorted(study["input_sha256"])[0]
    digest = study["input_sha256"].pop(first)
    with pytest.raises(ValueError, match="manifest"):
        verify_inputs(study, tmp_path)
    study["input_sha256"][first] = digest
    sample = tmp_path / first
    sample.parent.mkdir(parents=True)
    sample.write_bytes(b"changed")
    study["input_sha256"] = dict(sorted(study["input_sha256"].items()))
    assert hashlib.sha256(sample.read_bytes()).hexdigest() != digest
    with pytest.raises(ValueError, match="digest"):
        verify_inputs(study, tmp_path)


def test_derived_groups_preserve_rational_gaps_and_reject_leaks():
    from fractions import Fraction

    from scripts.verify_historical import read_rows

    row = [True, False, 4, 3, 1, 1, 5, 2]
    assert read_rows([row]) == ([True], [Fraction(4, 3)], [1], [Fraction(5, 2)], [False])
    for bad in [
        row + ["merchant.example"],
        [True, True, *row[2:]],
        [*row[:3], 0, *row[4:]],
        [*row[:2], "title", *row[3:]],
        [*row[:4], 0, *row[5:]],
    ]:
        with pytest.raises(ValueError, match="invalid derived group"):
            read_rows([bad])


def test_derived_offline_integrity_and_timing(tmp_path):
    import subprocess
    import sys
    from pathlib import Path

    from scripts.track_a_draft import configuration
    from scripts.verify_historical import derived_bytes, verify_derived

    study = configuration()
    raw = derived_bytes(study, Path("."))
    data = json.loads(raw)
    assert set(data) == {"groups", "runs", "policy"}
    assert len(data["groups"]) == 1381
    assert [len(run) for run in data["runs"]] == [6, 20, 25, 12, 4, 10]
    assert all(type(x) in (bool, int) for row in data["groups"] for x in row)
    assert all(type(x) in (int, float) for run in data["runs"] for pair in run for x in pair)
    spec = study["historical_replication"]["derived_check"]
    spec["sha256"] = hashlib.sha256(raw).hexdigest()
    (tmp_path / "study.json").write_text(json.dumps(study))
    (tmp_path / "derived.json").write_bytes(raw)
    (tmp_path / "verify_historical.py").write_bytes(
        Path("scripts/verify_historical.py").read_bytes()
    )
    subprocess.run(
        [sys.executable, "-I", "-S", "verify_historical.py", "study.json"],
        cwd=tmp_path,
        check=True,
    )
    with pytest.raises(ValueError, match="digest mismatch"):
        verify_derived(study, raw + b" ")
    data["runs"][0][0][1] += 1
    changed = json.dumps(data).encode()
    spec["sha256"] = hashlib.sha256(changed).hexdigest()
    with pytest.raises(ValueError, match="pilot timing or count"):
        verify_derived(study, changed)


def test_refit_exact_tie_prefers_stop_and_checks_transition_flow():
    from fractions import Fraction

    from scripts.verify_historical import pack_ratio, refit

    inputs = {
        "states": [
            [3, 1, 10000, 1, pack_ratio(1), pack_ratio(1), [[5000, 1]]],
            [3, 2, 5000, 1, pack_ratio(Fraction(1, 2)), pack_ratio(2), [[5000, 1]]],
            [3, 3, 5000, 1, pack_ratio(Fraction(1, 2)), pack_ratio(3), []],
        ],
        "fixed": [[1, 1], [0.5, 2], [0.5, 3]],
    }
    assert refit(inputs, Fraction(1, 2)) == (set(), 1)
    assert refit(inputs, Fraction(1, 4)) == ({(3, 1, 10000)}, 2)
    inputs["states"][-1][3] = 2
    with pytest.raises(ValueError, match="calibration flow"):
        refit(inputs, Fraction(1, 4))


def test_stopped_paths_cannot_restart_when_their_later_states_coincide():
    from scripts.verify_historical import evaluate_steps

    rows = [
        [4, [10000], 2, -50, -0.5, 0.02],
        [4, [10000, 5000], 1, 0, 0, 0.01],
        [4, [10000, 10000], 1, -50, -0.5, 0.01],
        [4, [10000, 5000, 5000], 1, -45, -0.45, 0.01],
        [4, [10000, 10000, 5000], 1, -5, -0.05, 0.01],
    ]
    decisions = {(4, 1, 10000), (4, 2, 10000), (4, 3, 5000)}
    increments = evaluate_steps([2, rows], decisions, 2, 1)
    assert increments["adaptive"] == pytest.approx([-0.505, -0.505, 2])
    assert increments["fixed"] == pytest.approx([-0.24, -0.24, 1])
    assert increments["search_all"] == pytest.approx([-0.72, -0.72, 3])
    with pytest.raises(ValueError, match="prefix flow"):
        evaluate_steps([2, rows[:-1]], decisions, 2, 1)
