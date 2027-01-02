"""Small synthetic fixtures for the offline feasibility screen."""
from decimal import Decimal

from scripts.audit_cijene_archives import canonical_gtin, owner_rows, package, screen


def test_gtin_validation():
    assert canonical_gtin("4006381333931") == "04006381333931"
    assert canonical_gtin("4006381333932") is None
    assert canonical_gtin("konzum:123") is None
    assert canonical_gtin("00000000") is None
    assert canonical_gtin("2000000000008") is None


def test_single_size_title_signal():
    assert package("Deterdžent 1,5 L") == ("volume", Decimal(1500))
    assert package("Deterdžent 1500ml") == ("volume", Decimal(1500))
    assert package("Čokolada 0.1 kg") == ("mass", Decimal(100))
    assert package("2 x 100 g") is None
    assert package("2 kom 100g") is None
    assert package("100 g + 20 g") is None
    assert package("100 g 200 g") is None


def row(stock="", size=("mass", Decimal(100)), title="chocolate 100 g"):
    return {"availability": stock, "size": size, "price": Decimal("2.00"),
            "category": "food", "title": title}


def test_independent_owner_and_stock_screen():
    deck = {c: row() for c in ("konzum", "kaufland", "lidl", "spar", "plodine")}
    assert len(owner_rows(deck)) == 3
    assert "schwarz" not in owner_rows({"lidl": row()})
    groups, _, _ = screen({"123": deck})
    assert groups["chain_4"] == {"123"}
    assert groups["owner_4"] == set()
    assert groups["size_corroborated_owner_3"] == {"123"}
    assert groups["explicit_stock_owner_3"] == set()
    for item in deck.values():
        item["availability"] = "1"
    groups, _, _ = screen({"123": deck})
    assert groups["size_and_explicit_stock_owner_3"] == {"123"}


def test_conflicting_size_blocks_strict_screen():
    deck = {c: row() for c in ("konzum", "kaufland", "spar", "tommy")}
    deck["tommy"] = row(size=("mass", Decimal(200)))
    groups, _, _ = screen({"123": deck})
    assert groups["owner_4"] == {"123"}
    assert groups["size_corroborated_owner_3"] == set()


def test_archive_pins_and_duplicate_rejection(tmp_path):
    from zipfile import ZipFile

    from scripts.audit_cijene_archives import scan, select_stores

    path = tmp_path / "fixture.zip"
    with ZipFile(path, "w") as z:
        z.writestr("konzum/stores.csv", "store_id,type,address,city,zipcode\n"
                   "02,supermarket,Second,Zagreb,10000\n"
                   "01,supermarket,First,Zagreb,10000\n")
        z.writestr("konzum/products.csv", "product_id,barcode,name,brand,category,unit,quantity\n"
                   "a,4006381333931,Chocolate 100g,B,Food,g,100\n"
                   "b,4006381333931,Chocolate 200g,B,Food,g,200\n"
                   "c,4006381333948,Tea 100g,C,Food,g,100\n")
        z.writestr("konzum/prices.csv", "store_id,product_id,price,available\n"
                   "02,a,1.00,1\n01,a,2.00,1\n01,b,3.00,0\n01,c,4.00,\n")
    with ZipFile(path) as z:
        pins = select_stores(z, ["konzum"])
        assert pins == {"konzum": ("01", "first")}
        decks, summary, present = scan(z, pins)
        assert present == ["konzum"]
        assert "04006381333931" not in decks
        assert decks["04006381333948"]["konzum"]["availability"] == ""
        assert summary["konzum"]["duplicate_gtin_keys"] == 1
        assert summary["konzum"]["store_price_rows"] == 3
        assert scan(z, {"konzum": ("01", "different")})[2] == []
