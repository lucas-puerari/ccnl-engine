"""Edilizia ANCE operai: what the firm and the worker owe to the Cassa Edile.

Testo coordinato signed on 24 March 2026 (sha256
22363708bbe4eec342bc220466f25fdb58a62564d52349e5f8addc05ffd55f08), PDF pages:

- p. 36, Art. 36: "nella misura del 2,25%", "per 5/6 a carico dei datori di
  lavoro e per 1/6 a carico dei lavoratori": 1.875% and 0.375%;
- pp. 333-336, the A.P.E. rate of each region from 1 October 2025;
- p. 99, Art. 108: the "contributo Fondo prepensionamenti" of 0.20%;
- p. 303, Allegato 39: the 0.20% of the fund for the qualification;
- p. 100, Art. 109: 1% for training and safety, 0.50% each.

Level 3, 176 hours of March 2026: 1,971.72 / 173 x 176 = 2,005.91, the
indennità territoriale of the province beside it, and 10.51 of EDR where the
table of the Cassa counts it.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.ccnl_engine.compensation.building_payslips import building_payslip

pytestmark = pytest.mark.census("edilizia-ance")

_NAPOLI = Decimal("2259.18")


def _owed(province: str, code: str) -> Decimal:
    result = building_payslip("edilizia-ance 3 operaio", hours=176, province=province)
    (amount,) = (i.amount for i in result.pay_items if i.item_id == code)
    return amount


def _item(code: str, share: str) -> str:
    return f"{code}_2026-03-regular_{share}"


@pytest.mark.parametrize(
    ("province", "pay"),
    [
        # 2,259.18 x 1.84%
        ("IT-NA", "41.57"),
        # 2,005.91 + 10.51 + 242.88 = 2,259.30 x 2.24%
        ("IT-BA", "50.61"),
        # 2,016.42 x 2.43%
        ("IT-RM", "49.00"),
        # 2,016.42 x 2.75%
        ("IT-GE", "55.45"),
        # 2,005.91 x 2.80%
        ("IT-TO", "56.17"),
        # 2,016.42 + 272.80 = 2,289.22 x 2.83%
        ("IT-BS", "64.78"),
        # 2,016.42 + 262.24 = 2,278.66 x 3.04%
        ("IT-VI", "69.27"),
    ],
    ids=["campania", "puglia", "lazio", "liguria", "piemonte", "lombardia", "veneto"],
)
def test_the_ape_rate_of_the_region(province: str, pay: str) -> None:
    """The rate of the region of the province, on the pay its Cassa counts."""
    assert _owed(province, _item("ape", "er")) == Decimal(pay)


def test_the_ape_rate_of_sicilia() -> None:
    """The table of Palermo starts in September: 2,016.42 + 256.96, x 1.86%."""
    result = building_payslip("edilizia-ance 3 operaio", 9, hours=176, province="IT-PA")
    (ape,) = (i.amount for i in result.pay_items if i.item_id.startswith("ape_"))
    assert ape == Decimal("42.28")


@pytest.mark.parametrize(
    ("share", "pay"),
    [("er", "42.36"), ("emp", "8.47")],
    ids=["firm_1.875", "worker_0.375"],
)
def test_the_contribution_of_art_36(share: str, pay: str) -> None:
    """2.25% of 2,259.18 at Napoli, five sixths and one sixth."""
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
    """4.52, 4.52 and 22.59 at Napoli, all of the firm."""
    due = (_NAPOLI * Decimal(rate)).quantize(Decimal("0.01"))
    assert _owed("IT-NA", _item(code, "er")) == due


@pytest.mark.parametrize("code", ["cpt", "scuola_edile"])
def test_the_training_and_safety_body_in_two_halves(code: str) -> None:
    """Vicenza keeps the two bodies: 0.50% each, 11.39."""
    assert _owed("IT-VI", _item(code, "er")) == Decimal("11.39")


def test_the_occupation_fund_is_suspended() -> None:
    """P. 332: the 0.10% "è sospeso" from 1 January 2026 to 31 December 2027."""
    result = building_payslip("edilizia-ance 3 operaio", hours=176, province="IT-VI")
    assert not [
        i for i in result.pay_items if "fondo_incentivo_occupazione" in i.item_id
    ]
