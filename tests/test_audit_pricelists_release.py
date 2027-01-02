import sqlite3

from scripts.audit_pricelists_release import (
    gtin,
    identity_summary,
    load_offers,
    load_products,
    offer,
)


def row(i, seller="one", product="p", **edits):
    return {
        "offer_id": str(i),
        "product_id": product,
        "merchant_name": seller,
        "price": 12,
        "currency": "USD",
        "in_stock": True,
        "observed_at": "2026-10-01T00:30:00+00:00",
        **edits,
    }


def test_currency_condition_and_time_are_checked_at_row_level():
    assert offer(row(1, currency="EUR"))[0] == "other_currency"
    assert offer(row(1, in_stock="true"))[0] == "not_explicitly_in_stock"
    assert offer(row(1, price=float("nan")))[0] == "invalid_price"
    assert offer(row(1, observed_at="2026-10-01"))[0] == "missing_timezone"
    assert offer(row(1, observed_at="2026-10-01T00:30:00+02:00"))[1][-1] == "2026-09-30"


def test_gtin_requires_valid_ascii_digits_and_checksum():
    assert gtin("9780140280197") == "09780140280197"
    assert gtin("09780140280197") == "09780140280197"
    assert gtin("9780140280198") is None
    assert gtin("0000000000000") is None
    assert gtin("978-0140280197") is None


def test_never_count_an_additional_seller_by_joining_product_aliases_or_days():
    with sqlite3.connect(":memory:") as db:
        rows = [
            row(1, seller="One"),
            row(2, seller=" one "),
            row(3, seller="two"),
            row(4, seller="three", product="q"),
            row(5, seller="four", product="q"),
            row(6, seller="two", observed_at="2026-10-02T00:00:00+00:00"),
            row(7, seller="three", observed_at="2026-10-02T00:00:00+00:00"),
            row(8, seller="four", observed_at="2026-10-02T00:00:00+00:00"),
        ]
        counts = load_offers(db, rows)
        assert counts["eligible_name_screen"] == 8
        load_products(
            db,
            [
                {
                    "product_id": "p",
                    "gtin": "9780140280197",
                    "category": "Book",
                    "currency": "USD",
                },
                {
                    "product_id": "q",
                    "gtin": "09780140280197",
                    "category": "Book",
                    "currency": "USD",
                },
            ],
        )
        result = identity_summary(db)
        assert result["days_3plus"] == 1
        assert result["days_4plus"] == 0
        assert result["distinct_gtins_3plus"] == 1
        assert result["canonical_gtin_day_screen"]["max_3plus_days"] == 1


def test_known_owner_aliases_reduce_candidate_counts():
    from scripts.audit_pricelists_release import partial_owner_summary

    with sqlite3.connect(":memory:") as db:
        load_offers(
            db,
            [
                row(1, seller="Oakley"),
                row(2, seller="Oakley Standard Issue"),
                row(3, seller="Sunglass Hut Affiliate Program"),
                row(4, seller="other"),
            ],
        )
        load_products(
            db,
            [
                {
                    "product_id": "p",
                    "gtin": "9780140280197",
                    "category": None,
                    "currency": "USD",
                },
            ],
        )
        assert identity_summary(db)["distinct_gtins_4plus"] == 1
        result = partial_owner_summary(db)
        assert result["candidate_upper_bound"]["max_names"] == 2
        assert result["candidate_upper_bound"]["products_3plus"] == 0
        assert result["dates_3plus"] == {}
