"""Synthetic checks for the offline archive audit."""

from collections import Counter
from datetime import datetime

import pytest

from scripts.audit_datafiniti import audit, key_candidate, merchant, quotes, summarize


def test_rounded_numbers_cannot_generate_or_override_a_key():
    assert key_candidate("model/889349143674", "8.89349E+11", "") is None
    assert key_candidate("889349143674,0889349143674", "8.89349E+11", "") == "00889349143674"
    assert key_candidate("889349143674,889951000730", "8.89349E+11", "") is None
    assert key_candidate("889349143674", "8.89349E+11", "889951000730") is None
    assert key_candidate("889349143674", "8.89951E+11", "") is None
    assert key_candidate("889349143673", "", "") is None
    assert key_candidate("050036331357", "50036331357", "") == "00050036331357"


def test_same_day_alias_and_host_counts_are_distinct():
    assert merchant("Best Buy") == merchant("Bestbuy.com")
    assert merchant("BuyDig") == merchant("Beach Camera")
    t = datetime(2018, 1, 1, 12)
    day = t.date()
    candidates = {
        ("sku", day, name): [(t, host, 100, name)]
        for name, host in [("a", "x"), ("b", "x"), ("c", "y"), ("d", "z")]
    }
    candidates["sku", day, "d"].append((t, "z", 101, "d"))
    report = summarize(Counter(), {}, candidates, {"sku": {"one"}})
    assert report["key_with_partial_alias_collapse"]["at_least_4"]["products"] == 1
    assert report["single_observation_per_merchant_day"]["at_least_3"]["products"] == 1
    assert report["three_hosts_same_recorded_timestamp_product_days"] == 0
    assert report["host_diversity"]["at_least_3_merchant_labels"]["product_days_by_host_count"] == {
        2: 1
    }
    conflict = summarize(Counter(), {}, candidates, {"sku": {"one", "two"}})
    assert conflict["key_with_partial_alias_collapse"]["at_least_3"]["products"] == 0


def test_exclude_ambiguous_quotes():
    base = dict(
        currency="USD",
        availability="Yes",
        condition="New",
        merchant="A",
        amountMin="70",
        amountMax="70.00",
        isSale="FALSE",
    )
    row = {"prices." + k: v for k, v in base.items()}
    assert quotes(row) == 70
    for key, value in [
        ("availability", ""),
        ("condition", "Used"),
        ("amountMax", "71"),
        ("amountMax", "bad"),
        ("isSale", "TRUE"),
        ("currency", "CAD"),
    ]:
        assert quotes(row | {"prices." + key: value}) is None


def test_refuse_unpinned_bytes(tmp_path):
    path = tmp_path / "unverified.zip"
    path.write_bytes(b"placeholder")
    with pytest.raises(ValueError, match="digest"):
        audit(path)
