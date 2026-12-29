"""Edilizia ANCE art. 17: the eight hours of the 4 November of the operai.

Testo coordinato (sha256
22363708bbe4eec342bc220466f25fdb58a62564d52349e5f8addc05ffd55f08), PDF p. 19:
"Per la festività soppressa del 4 novembre, agli operai è corrisposto
dall'impresa un trattamento economico nella misura di otto ore della
retribuzione calcolata sugli elementi di cui al punto 4) dell'art. 24. Per gli
addetti ai lavori discontinui sono corrisposte 9,6 ore".  Arts. 5-bis (p. 11)
and 18 (p. 19) put the 4.95% and the 18.5% on the festività of point 3 alone,
which does not list it; the Cassa Edile di Vicenza (circolare 1/2026, sha256
9e29904b..., p. 4) says "con l'esclusione del 18,50%" and "spettante
all'operaio anche se ammalato od infortunato".

Level 3 in 2026: 8.40 of minimo and 3.00 of ex contingenza as Allegato A prints
them, 11.40 x 8 = 91.20, without the EDR; at the row b) 5.81 + 2.47 = 8.28 x 9.6 =
79.49; four hours for a part time of 20 hours, 45.60; in Napoli the 1.44 of
indennità territoriale is in point 3, 12.84 x 8 = 102.72.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("edilizia-ance")

_LEVEL_3 = "edilizia-ance 3 operaio"


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}


_NOVEMBER = 11
_OF_POINT_3 = ("riposi_annui", "cassa_edile", "cassa_edile_accrual", "quota_nazionale")
_FIRST, _LAST = date(2026, 11, 2), date(2026, 11, 6)


@pytest.mark.parametrize(
    ("worker", "weekly", "province", "amount"),
    [
        (_LEVEL_3, None, None, "91.20"),
        ("edilizia-ance D1 operaio", None, None, "79.49"),
        (_LEVEL_3, 20, None, "45.60"),
        (_LEVEL_3, None, "IT-NA", "102.72"),
    ],
    ids=["level_3", "row_b", "part_time", "napoli"],
)
def test_the_fourth_of_november(
    worker: str, weekly: int | None, province: str | None, amount: str
) -> None:
    """Eight hours of points 3 and 4, 9.6 for the discontinui, by itself."""
    result = building_payslip(
        worker, _NOVEMBER, hours=84, holidays=1, weekly=weekly, province=province
    )
    assert _items(result)["former_holiday"] == Decimal(amount)


def test_it_is_out_of_the_percentages_and_of_the_funds() -> None:
    """Arts. 5-bis and 18: the same 4.95%, 18.5% and quota as in October."""
    november = _items(building_payslip(_LEVEL_3, _NOVEMBER, hours=168, holidays=1))
    october = _items(building_payslip(_LEVEL_3, 10, hours=168, holidays=1))
    assert "former_holiday" not in october
    for code in (
        "riposi_annui",
        "cassa_edile",
        "cassa_edile_accrual",
        "quota_nazionale",
    ):
        assert november[code] == october[code]


@pytest.mark.parametrize(
    "event",
    [SicknessEpisode("a", _FIRST, _LAST), WorkInjuryEvent(_FIRST, _LAST)],
    ids=["sickness", "injury"],
)
def test_the_sick_and_the_injured_have_it(event: WorkEvent) -> None:
    """Vicenza, p. 4: "anche se ammalato od infortunato"."""
    result = building_payslip(
        _LEVEL_3, _NOVEMBER, hours=128, holidays=1, events=(event,)
    )
    assert _items(result)["former_holiday"] == Decimal("91.20")


def test_not_after_the_end_of_the_employment() -> None:
    """The day is owed to who is employed on it."""
    result = building_payslip(
        _LEVEL_3, _NOVEMBER, hours=16, holidays=1, ended=date(2026, 11, 3)
    )
    assert "former_holiday" not in _items(result)
