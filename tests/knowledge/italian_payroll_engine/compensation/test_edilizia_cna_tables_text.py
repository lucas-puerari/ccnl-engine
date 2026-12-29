"""Edilizia artigianato: the tables of the pay.

- Allegato A of the text of 20 May 2025 (FENEAL print, sha256
  0c6e4b8d8ade933714625ae443c2fce283ad503acf121c22bd5177dfe7bc5d94), PDF p. 156:
  the monthly minimi of May 2025, January 2026, 2027 and 2028, for the operai and
  the impiegati of a level alike (Art. 77, p. 102).
- Renewal of 30 January 2020 (CNEL archive 117325, sha256
  390eb071f8ee545aece249e1dcb979c24ff2039d480fb120f51b0e9fc1c29baf), pp. 6 and 10:
  the ex contingenza of each level and the EDR of 10.33, frozen since 1992.
- Art. 78 (p. 121): 140.00 a month to a quadro, "con assorbimento dell'eventuale
  superminimo individuale fino a concorrenza del 50%": 100.00 of superminimo take
  off 70.00, 30.00 all of it.
- Art. 14 (p. 36) and Art. 48 (p. 85): an hour is the month over 173.
- Art. 56 (pp. 87-88): one increment every two years, five at most, from the month
  after the one the two years end in.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_CNA = "edilizia-artigianato-cna"
_STARTS = (date(2025, 5, 1), date(2026, 1, 1), date(2027, 1, 1), date(2028, 1, 1))
_TABLE = {
    "7": ("2147.21", "2218.96", "2290.71", "2358.36", "534.28"),
    "6": ("1912.08", "1975.08", "2038.08", "2097.48", "529.11"),
    "5": ("1593.54", "1646.04", "1698.54", "1748.04", "522.91"),
    "4": ("1485.23", "1533.88", "1582.53", "1628.40", "520.12"),
    "3": ("1381.22", "1426.72", "1472.22", "1515.12", "517.85"),
    "2": ("1239.90", "1280.15", "1320.40", "1358.35", "515.27"),
    "1": ("1062.30", "1097.30", "1132.30", "1165.30", "512.58"),
}


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}


@pytest.mark.parametrize("level", _TABLE)
def test_the_minimi_of_allegato_a(level: str) -> None:
    """The four columns of the table, the quadro on those of level 7."""
    ccnl = load_ccnl(_CNA)
    codes = ("7", "7Q") if level == "7" else (level,)
    for code in codes:
        salary = ccnl.level_by_code(code).base_salary
        assert [str(salary.value_at(day)) for day in _STARTS] == list(_TABLE[level][:4])


@pytest.mark.parametrize("level", _TABLE)
def test_an_impiegato_is_paid_by_the_month(level: str) -> None:
    """The minimo of January 2026, the ex contingenza and the EDR."""
    items = _items(building_payslip(f"{_CNA} {level} impiegato"))

    assert items["base_salary"] == Decimal(_TABLE[level][1])
    assert items["allowance_CONTINGENZA"] == Decimal(_TABLE[level][4])
    assert items["allowance_EDR"] == Decimal("10.33")


@pytest.mark.parametrize(
    ("level", "minimo", "contingenza"),
    [
        ("5", "1522.35", "483.62"),
        ("4", "1418.62", "481.04"),
        ("3", "1319.51", "478.94"),
        ("2", "1183.95", "476.55"),
        ("1", "1014.84", "474.06"),
    ],
)
def test_an_operaio_is_paid_by_the_hour(
    level: str, minimo: str, contingenza: str
) -> None:
    """160 hours, each a 173rd of the month: 1,426.72 x 160 / 173 at level 3."""
    items = _items(building_payslip(f"{_CNA} {level} operaio", hours=160))

    assert items["base_salary"] == Decimal(minimo)
    assert items["allowance_CONTINGENZA"] == Decimal(contingenza)
    assert items["allowance_EDR"] == Decimal("9.55")


@pytest.mark.parametrize(
    ("superminimo", "function"),
    [(None, "140.00"), ("30.00", "110.00"), ("100.00", "70.00")],
)
def test_the_function_allowance_of_a_quadro(
    superminimo: str | None, function: str
) -> None:
    """Art. 78: the superminimo takes off half of the 140.00 at most."""
    individual = (
        ()
        if superminimo is None
        else (IndividualElement(code="superminimo", monthly=Decimal(superminimo)),)
    )
    items = _items(building_payslip(f"{_CNA} 7Q quadro", individual=individual))

    assert items["allowance_IND_FUN"] == Decimal(function)


@pytest.mark.parametrize(
    ("level", "hired", "amount"),
    [
        ("7", date(2015, 1, 1), "83.65"),
        ("6", date(2015, 1, 1), "77.10"),
        ("5", date(2015, 1, 1), "62.75"),
        ("4", date(2015, 1, 1), "57.70"),
        ("3", date(2015, 1, 1), "53.90"),
        ("2", date(2015, 1, 1), "49.30"),
        ("3", date(2024, 2, 10), "10.78"),
    ],
)
def test_the_seniority_of_an_impiegato(level: str, hired: date, amount: str) -> None:
    """Art. 56: five increments after ten years, the first in March 2026."""
    items = _items(building_payslip(f"{_CNA} {level} impiegato", hired=hired))

    assert items["seniority"] == Decimal(amount)


def test_the_first_increment_waits_for_the_month_after() -> None:
    """The two years end on 9 March 2026: nothing in March, 10.78 in April."""
    worker = f"{_CNA} 3 impiegato"
    march = _items(building_payslip(worker, hired=date(2024, 3, 10)))
    april = _items(building_payslip(worker, 4, hired=date(2024, 3, 10)))

    assert "seniority" not in march
    assert april["seniority"] == Decimal("10.78")
