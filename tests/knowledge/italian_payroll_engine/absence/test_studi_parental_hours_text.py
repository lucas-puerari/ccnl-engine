"""The parental leave by the hour of the Studi professionali, art. 114.

CCNL Studi professionali, testo ufficiale April 2026, PDF sha256 35cc1ec44a28,
p. 112: "per ogni mese di congedo parentale, al genitore lavoratore saranno
riconosciute, a richiesta, 174 ore di congedo", and "il calcolo dell'indennità
economica prevista dalla legge e da erogare per ogni ora di congedo viene
effettuato prendendo come base di computo il monte ore".

By hand, level 3 with two scatti, 1,750.37: an INPS day is 1,750.37 x 14 / 12 /
30 = 68.0699, a month at 80% 1,633.68, an hour of it 1,633.68 / 174 = 9.3889.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")

_BORN = date(2025, 6, 1)
_BASE = InpsSicknessBase(Decimal("1750.37"), Decimal(0))
_NONE = ParentalLeaveTaken(0, 0, 0)


def _paid(event: object, month: int) -> dict[str, Decimal]:
    result = commercio_run(
        event,  # type: ignore[arg-type]
        month=month,
        ccnl_id="studi-professionali-confprofessioni",
        level_code="3",
        category=WorkerCategory.IMPIEGATO,
    )
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


def _leave(total: int, a_day: int = 4) -> HourlyParentalLeaveEvent:
    """Return ``total`` hours, ``a_day`` on each weekday from 2 March 2026.

    Returns:
        The leave, its last day with the hours left.
    """
    hours: list[LeaveHours] = []
    day, left = date(2026, 3, 2), total
    while left:
        if day.weekday() < 5:
            hours.append(LeaveHours(day, Decimal(min(a_day, left))))
            left -= int(hours[-1].hours)
        day += timedelta(days=1)
    return HourlyParentalLeaveEvent(
        tuple(hours), _BORN, _NONE, Decimal(8), parental_base_pay=_BASE
    )


def test_the_hours_of_a_month_pay_the_month() -> None:
    """174 hours from March to April pay the thirty days of April."""
    whole = ParentalLeaveEvent(
        date(2026, 4, 1), date(2026, 4, 30), _BORN, _NONE, parental_base_pay=_BASE
    )
    leave = _leave(174)
    by_hour = [_paid(leave, month)["inps"] for month in (3, 4)]

    assert by_hour == [Decimal("826.23"), Decimal("807.45")]
    assert sum(by_hour) == _paid(whole, 4)["inps"] == Decimal("1633.68")


@pytest.mark.parametrize(
    ("hours", "taken", "inps"),
    [(4, "41.19", "37.56"), (40, "411.85", "375.56")],
    ids=["four-hours", "forty-hours"],
)
def test_hours_that_make_no_whole_day(hours: int, taken: str, inps: str) -> None:
    """Each hour is 9.3889 of INPS and 1,750.37 / 170 off the pay."""
    assert _paid(_leave(hours), 3) == {"abs": Decimal(taken), "inps": Decimal(inps)}
