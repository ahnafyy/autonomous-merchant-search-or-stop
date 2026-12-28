"""Synthetic tests for the price-list feasibility screen, not live evidence."""
import csv
from decimal import Decimal

import pytest

from scripts.audit_croatian_webshops import (
    canon,
    decimal_price,
    direct_stock_summary,
    overlaps,
    row_gtin,
    scan,
)


def test_gtins_are_canonical_and_checksum_checked():
    assert canon("4006381333931") == "04006381333931"
    assert canon("04006381333931") == "04006381333931"
    assert canon("4006381333932") is None
    assert canon("00000000") is None
    assert canon("4.006381333931e12") is None
    assert canon("2000000000008") is None


def test_disagreeing_identifier_fields_are_not_matched():
    assert row_gtin({"a": "4006381333931", "b": ""}, ("a", "b")) == "04006381333931"
    assert row_gtin({"a": "4006381333931", "b": "123"}, ("a", "b")) is None
    assert row_gtin({"a": "4006381333931", "b": "5012345678900"}, ("a", "b")) is None


@pytest.mark.parametrize("value", ["0", "-1", "NaN", "Infinity", "", "2 EUR"])
def test_price_rejects_invalid_values(value):
    assert decimal_price(value) is None


def test_duplicate_code_and_sale_exclusions(tmp_path):
    path = tmp_path / "bukal.csv"
    with path.open("w", newline="") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow([
            "naziv", "sifra", "marka", "maloprodajna_cijena",
            "barkod", "posebni_oblik_prodaje", "dostupnost", "kategorija",
        ])
        writer.writerows([
            ["a", "one", "Brand", "12,30", "4006381333931", "ne", "dostupno", "x"],
            ["a", "two", "Brand", "12,30", "4006381333931", "ne", "dostupno", "x"],
            ["b", "three", "Brand", "5", "5012345678900", "da", "dostupno", "x"],
            ["c", "four", "Brand", "100", "012345678905", "ne", "nedostupno", "x"],
            ["d", "five", "Brand", "8,25", "01200130019296", "ne", "dostupno", "x"],
        ])
    rows, counts, labels = scan(path, "bukal")
    assert counts["duplicate_gtin_rows"] == 2
    assert counts["promotional_or_ambiguous"] == 1
    assert counts["explicit_unavailable"] == 1
    assert labels == {"dostupno": 1, "nedostupno": 1}
    assert rows["01200130019296"]["price"] == Decimal("8.25")
    assert len(rows) == 1


def test_posted_price_not_equivalent_to_available_stock():
    row = {
        "title": "brand model red", "brand": "brand", "price": Decimal("50"),
        "available_label": True, "stock_unambiguous": True,
    }
    key = "01200130019296"
    data = {
        "a": {key: row},
        "b": {key: row | {"stock_unambiguous": False}},
        "c": {key: row | {"available_label": False, "stock_unambiguous": False}},
        "marketplace": {key: row},
    }
    stats, bands = overlaps(data, sorted(data))
    assert stats["posted_4_plus"] == 1
    assert stats["available_label_3_plus"] == 1
    assert stats["nonconflicting_stock_label_3_plus"] == 0
    assert bands == {"25_to_under_100": 1}
    narrowed, _ = overlaps(data, ["a", "b", "c"])
    assert narrowed["posted_3_plus"] == 1
    assert narrowed["available_label_3_plus"] == 0
    assert narrowed["nonconflicting_stock_label_2_plus"] == 0


def test_direct_stock_intersection_and_exact_title_dependence():
    row = {
        "title": "brand model red", "brand": "brand", "price": Decimal("50"),
        "available_label": True, "stock_unambiguous": True,
    }
    data = {
        "a": {"one": row, "two": row},
        "b": {"one": row | {"brand": ""}, "two": row},
        "c": {
            "one": row | {"title": "model red"},
            "two": row | {"stock_unambiguous": False},
        },
    }
    summary = direct_stock_summary(data, ["a", "b", "c"])
    assert summary["fully_intersecting_stock_label_gtins"] == 1
    assert summary["missing_brand_counts"] == {"a": 0, "b": 1, "c": 0}
    assert summary["pair_exact_normalized_title_counts"] == {
        "a__b": 1, "a__c": 0, "b__c": 0,
    }
    assert summary["counts"]["posted_3_plus"] == 1
    with pytest.raises(ValueError, match="invalid declared stock-source"):
        direct_stock_summary(data, ["a", "b", "b"])


def test_chipoteka_secondary_field_diagnostic_does_not_admit_stock(tmp_path):
    path = tmp_path / "chipoteka.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow([
            "Naziv proizvoda", "Šifra proizvoda", "Marka", "Maloprodajna cijena",
            "Barkod", "EAN barkod", "Posebni oblik prodaje",
        ])
        writer.writerows([
            ["model A", "one", "Brand", "10", "4006381333931", "A-47", ""],
            ["model B", "two", "Brand", "20", "5012345678900", "4006381333931", ""],
            ["model C", "three", "Brand", "30", "012345678905", "4006381333932", ""],
            ["model D", "four", "Brand", "40", "01200130019296", "", ""],
        ])
    strict, _, _ = scan(path, "chipoteka")
    assert set(strict) == {"01200130019296"}
    alternate, counts, labels = scan(path, "chipoteka", model_field_diagnostic=True)
    assert set(alternate) == {"01200130019296", "04006381333931"}
    assert counts["model_like_secondary_candidates_before_other_filters"] == 1
    assert labels == {"unknown": 2}
    assert not any(r["stock_unambiguous"] for r in alternate.values())
    with pytest.raises(ValueError, match="source-specific"):
        scan(path, "elipso", model_field_diagnostic=True)


def test_zentro_explicit_unavailable_and_indicated_promotion(tmp_path):
    path = tmp_path / "zentro.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow([
            "Naziv proizvoda", "Šifra proizvoda", "Marka proizvoda",
            "Maloprodajna cijena", "Barkod", "Posebni oblik prodaje", "Dostupnost",
        ])
        writer.writerows([
            ["model A", "one", "Brand", "10", "4006381333931", "", "dostupno"],
            ["model B", "two", "Brand", "20", "5012345678900", "", "nije dostupno"],
            ["model C", "three", "Brand", "30", "012345678905", "akcija", "dostupno"],
        ])
    rows, counts, _ = scan(path, "zentro")
    assert set(rows) == {"04006381333931"}
    assert counts["explicit_unavailable"] == counts["promotional_or_ambiguous"] == 1
    assert rows["04006381333931"]["stock_unambiguous"]
