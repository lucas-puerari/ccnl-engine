"""Edilizia ANCE operai: what the firm and the worker owe to the Cassa Edile.

Testo coordinato signed on 24 March 2026 (sha256
22363708bbe4eec342bc220466f25fdb58a62564d52349e5f8addc05ffd55f08), PDF pages:

- p. 36, Art. 36: "nella misura del 2,25%", "per 5/6 a carico dei datori di
  lavoro e per 1/6 a carico dei lavoratori": 1.875% and 0.375%;
- pp. 333-336, the A.P.E. rate of each region from 1 October 2025;
- p. 99, Art. 108: the "contributo Fondo prepensionamenti" of 0.20%;
- p. 303, Allegato 39: the 0.20% of the fund for the qualification;
- p. 100, Art. 109: 1% for training and safety, 0.50% each.

Level 3, 176 hours of March 2026: (8.40 + 3.00) x 176 = 2,006.40, the
indennità territoriale of the province beside it, and 10.56 of EDR where the
table of the Cassa counts it.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-ance")

_NAPOLI = Decimal("2259.66")


def _owed(province: str, code: str) -> Decimal:
    result = building_payslip("edilizia-ance 3 operaio", hours=176, province=province)
    (amount,) = (i.amount for i in result.pay_items if i.item_id == code)
    return amount


def _item(code: str, share: str) -> str:
    return f"{code}_2026-03-regular_{share}"


@pytest.mark.parametrize(
    ("province", "pay"),
    [
        # 2,259.66 x 1.84%
        ("IT-NA", "41.58"),
        # 2,006.40 + 10.56 + 242.88 = 2,259.84 x 2.24%
        ("IT-BA", "50.62"),
        # 2,016.96 x 2.43%
        ("IT-RM", "49.01"),
        # 2,016.96 x 2.75%
        ("IT-GE", "55.47"),
        # 2,006.40 x 2.80%
        ("IT-TO", "56.18"),
        # 2,016.96 + 272.80 = 2,289.76 x 2.83%
        ("IT-BS", "64.80"),
        # 2,016.96 + 262.24 = 2,279.20 x 3.04%
        ("IT-VI", "69.29"),
        # 2,016.96 + 273.86 = 2,290.82 x 2.99%
        ("IT-AO", "68.50"),
        # 2,016.96 + 265.76 = 2,282.72 x 3.06%
        ("IT-TN", "69.85"),
        # 2,006.40 + 225.28 = 2,231.68 x 2.63%
        ("IT-TE", "58.69"),
        # 2,006.40 + 246.40 = 2,252.80 x 2.33%
        ("IT-IS", "52.49"),
        # 2,016.96 + 255.20 = 2,272.16 x 1.80%, 0.31% less than the region
        ("IT-MT", "40.90"),
        # 2,006.40 + 248.16 = 2,254.56 x 1.66%
        ("IT-CS", "37.43"),
    ],
    ids=[
        "campania",
        "puglia",
        "lazio",
        "liguria",
        "piemonte",
        "lombardia",
        "veneto",
        "aosta",
        "trentino_alto_adige",
        "abruzzo",
        "molise",
        "basilicata",
        "calabria",
    ],
)
def test_the_ape_rate_of_the_region(province: str, pay: str) -> None:
    """The rate of the region of the province, on the pay its Cassa counts."""
    assert _owed(province, _item("ape", "er")) == Decimal(pay)


def test_the_least_ape_of_basilicata() -> None:
    """34 euro, on the 2.11% of the region: 1,600 x 2.11%, not x 1.80%.

    120 hours: 12.8364 x 120 x 1.80% would be 27.73.
    """
    result = building_payslip("edilizia-ance 3 operaio", hours=120, province="IT-PZ")
    (ape,) = (i.amount for i in result.pay_items if i.item_id == _item("ape", "er"))
    assert ape == Decimal("34.00")


def test_the_ape_rate_of_sicilia() -> None:
    """The table of Palermo starts in September: 2,016.96 + 256.96, x 1.86%."""
    result = building_payslip("edilizia-ance 3 operaio", 9, hours=176, province="IT-PA")
    (ape,) = (i.amount for i in result.pay_items if i.item_id.startswith("ape_"))
    assert ape == Decimal("42.29")


@pytest.mark.parametrize(
    ("share", "pay"),
    [("er", "42.37"), ("emp", "8.47")],
    ids=["firm_1.875", "worker_0.375"],
)
def test_the_contribution_of_art_36(share: str, pay: str) -> None:
    """2.25% of 2,259.66 at Napoli, five sixths and one sixth."""
    assert _owed("IT-NA", _item("cassa_edile_contributi", share)) == Decimal(pay)


@pytest.mark.parametrize(
    ("code", "rate"),
    [
        ("fondo_prepensionamenti", "0.002"),
        ("fondo_qualificazione_settore", "0.002"),
        ("formazione_sicurezza", "0.01"),
    ],
)
def test_the_national_funds(code: str, rate: str) -> None:
    """4.52, 4.52 and 22.60 at Napoli, all of the firm."""
    due = (_NAPOLI * Decimal(rate)).quantize(Decimal("0.01"))
    assert _owed("IT-NA", _item(code, "er")) == due


@pytest.mark.parametrize("code", ["cpt", "scuola_edile"])
def test_the_training_and_safety_body_in_two_halves(code: str) -> None:
    """Vicenza keeps the two bodies: 0.50% each, 11.40."""
    assert _owed("IT-VI", _item(code, "er")) == Decimal("11.40")


def test_the_occupation_fund_is_suspended() -> None:
    """P. 332: the 0.10% "è sospeso" from 1 January 2026 to 31 December 2027."""
    result = building_payslip("edilizia-ance 3 operaio", hours=176, province="IT-VI")
    assert not [
        i for i in result.pay_items if "fondo_incentivo_occupazione" in i.item_id
    ]
