"""Edilizia artigianato art. 20: the eight hours of the 4 November of the operai.

Print of 20 May 2025 (PDF 0c6e4b8d8ade...), p. 42: "per la festività soppressa
del 4 novembre agli operai è corrisposto dall'impresa un trattamento economico
nella misura di 8 ore della retribuzione calcolata sugli elementi di cui al
punto 3) dell'Art. 25".  Arts. 7 (p. 32) and 21 (p. 42) put the 4.95% and the
18.5% on the festività of point 3 of the article alone, which does not list it.
The impiegati have 1/25 of the month (Art. 47, p. 84).

Eight hours of 173 in 2026, each element to the cent: level 1 50.74 of minimo and
23.70 of ex contingenza, 74.44; level 3 65.98 + 23.95 = 89.93; level 4 70.93 + 24.05
= 94.98; level 3 at twenty hours a week, four hours, 32.99 + 11.97 = 44.96.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_LEVEL_3 = "edilizia-artigianato-cna 3 operaio"
_NOVEMBER = 11


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}


@pytest.mark.parametrize(
    ("level", "weekly", "amount"),
    [
        ("1", None, "74.44"),
        ("3", None, "89.93"),
        ("4", None, "94.98"),
        ("3", 20, "44.96"),
    ],
)
def test_the_fourth_of_november(level: str, weekly: int | None, amount: str) -> None:
    """Eight hours of the point 3, without the EDR, paid by itself."""
    worker = f"edilizia-artigianato-cna {level} operaio"
    result = building_payslip(worker, _NOVEMBER, hours=168, weekly=weekly)
    assert _items(result)["former_holiday"] == Decimal(amount)


def test_it_is_out_of_the_percentages() -> None:
    """The 4.95%, the 18.5% and the Cassa Edile are the ones of October."""
    november = _items(building_payslip(_LEVEL_3, _NOVEMBER, hours=168))
    october = _items(building_payslip(_LEVEL_3, 10, hours=168))
    assert "former_holiday" not in october
    for code in ("riposi_annui", "cassa_edile", "cassa_edile_accrual"):
        assert november[code] == october[code]


def test_the_impiegati_keep_the_twenty_fifth() -> None:
    """Art. 47: 1/25 of the month, not the eight hours."""
    clerk = building_payslip("edilizia-artigianato-cna 5 impiegato", _NOVEMBER)
    assert "former_holiday" not in _items(clerk)
