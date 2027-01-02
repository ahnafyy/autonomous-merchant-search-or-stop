import pytest

from scripts.us_frame_precision import audit, exposure


def test_equal_dates_and_duplicate_products():
    a = exposure({"a": 10, "b": 10, "c": 10, "d": 10})
    assert a["equivalent_equal_dates"] == 4
    assert a["half_width_per_cent_date_sd"] == pytest.approx(0.98)
    assert exposure({"a": 1000})["equivalent_equal_dates"] == 1
    assert exposure({"a": 1, "b": 9, "c": 10})["top_two_share"] == 0.95


def test_reject_invalid_or_incomplete_counts():
    for v in ({}, {"a": 0}, {"b": -1}, {"a": True}):
        with pytest.raises(ValueError):
            exposure(v)
    block = {"dates_3plus": {"a": 10}, "candidate_upper_bound": {"days_3plus": 12}}
    with pytest.raises(ValueError, match="disagree"):
        audit({"partial_owner_screen": block})
