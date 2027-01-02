from decimal import Decimal

import pytest

from scripts.audit_personal_care import SOURCES, audit, screen, summarize, volume


@pytest.mark.parametrize(
    "title",
    [
        "2 x 40 ml",
        "30ml + 20ml",
        "40ml gratis",
        "3×40ml",
        "30 ml SET",
        "100g",
        "0ml",
        "TUBE 50ml+5g",
    ],
)
def test_ambiguous_or_missing_ml(title):
    assert volume(title) is None


def test_decimal_and_formula():
    assert volume("B5+ 40ml") == 40
    assert volume("balm 7,5 ML") == Decimal("7.5")
    assert volume("cream,236ml") == 236


def test_stock_code_and_price_gates():
    row = dict(
        naziv="Test 10ml",
        sifra="A",
        marka="Bioderma",
        barkod="4006381333931",
        jedinica_mjere="kom",
        maloprodajna_cijena="2,00",
        poseban_oblik_prodaje="ne",
        naziv_posebnog_oblika_prodaje="",
        dostupnost="dostupno",
    )
    assert len(screen([row])[0]) == 1
    for change in (
        {"dostupnost": "nedostupno"},
        {"dostupnost": ""},
        {"maloprodajna_cijena": "2e2"},
        {"naziv_posebnog_oblika_prodaje": "promo"},
        {"marka": "other"},
        {"barkod": "4006381333932"},
    ):
        assert not screen([row | change])[0]
        if "barkod" not in change:
            assert not screen([row, row | change])[0]


def test_distinguish_formula_size_and_price_ties():
    data = {
        s: {
            "03337875816809": (
                "la roche posay",
                Decimal(2),
                "Cicaplast Baume B5+ 40ml",
                40,
            ),
            "k": ("bioderma", Decimal(2), "example 40ml", 40),
        }
        for s in SOURCES
    }
    data["prima"]["k"] = ("bioderma", Decimal(2), "example 50ml", 50)
    out = summarize(data)
    assert out["matched_ml"] == 1 and out["losses"] == {"different_volume": 1}
    assert out["distinct_prices"] == {"1": 1} and out["without_loreal"] == 0
    assert out["anchor_cues"]["3337875816809"]
    data["salus"]["03337875816809"] = (
        "la roche posay",
        Decimal(3),
        "Cicaplast B5 SPF50 balzam 40ml",
        40,
    )
    assert not summarize(data)["anchor_cues"]["3337875816809"]


def test_reject_wrong_release(tmp_path):
    with pytest.raises(ValueError, match="publication date"):
        audit(tmp_path, {"date": "2026-12-29"})
    (tmp_path / "mandis.csv").write_text("test")
    with pytest.raises(ValueError, match="unexpected source"):
        audit(
            tmp_path,
            {
                "date": "2026-12-30",
                "csv_receipts": [
                    dict(
                        source="mandis",
                        returncode=0,
                        receipt="200 4 1",
                        url="20261230T",
                        sha256="wrong",
                    )
                ],
            },
        )
