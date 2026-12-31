import pytest

from scripts.us_identity import classify, duplicate_pair, exact, flagged, valid


def test_real_collision_pattern():
    d = [["Little fig tree", "Little fig tree", "Cotton jogging pants"]]
    assert flagged(d) and duplicate_pair(d)
    assert classify("1234", d) == "unresolved"


def test_editorial_changes():
    d = [
        [
            "Aiden Precision Coffee Maker",
            "Fellow Aiden Precision Coffee Maker",
            "Aiden® Precision Coffee Maker",
        ]
    ]
    assert not flagged(d) and not exact(d)
    assert classify("A1", d) == "full_review"


def test_three_in_one_day_only():
    t = "Precision Coffee Maker"
    assert classify("A1", [[t, t, "bicycle", t]]) == "subset_review"
    assert classify("A1", [[t, t, "bicycle"], [t, t, "oak tree"]]) == "unresolved"


@pytest.mark.parametrize("change", ["12 oz", "16 oz red", "16 oz bundle", "16 oz used", ""])
def test_conflicting_specs_or_missing(change):
    name = "Artisan precision dark filter coffee "
    a = name + "16 oz"
    assert classify("123", [[a, a, name + change if change else ""]]) == "unresolved"


def test_corrupt_symbol_and_checksum():
    a = "Forest Coloring Book"
    assert classify("123", [[a, a + "â„¢", a + "™"]]) == "original_exact"
    assert valid("071662000646") and not valid("071662000647")
