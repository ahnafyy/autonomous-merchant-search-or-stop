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
