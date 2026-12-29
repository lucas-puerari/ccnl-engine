"""Turismo arts. 127 c. 6 and 128 cc. 2 and 5, 2010 scan pp. 123-124.

A day of level 4 in November 2026: 1,695.69 / 26 = 65.22 (small hotels
1,688.98 / 26 = 64.96); an hour 1,695.69 / 172 = 9.8587 (9.8197).

- "Il trattamento di cui al presente articolo non è dovuto nei casi di
  coincidenza delle festività sopra elencate con uno dei giorni di
  sospensione dal servizio o dalla retribuzione per provvedimenti
  disciplinari": suspended from Sunday 1 to Tuesday 3 November, Ognissanti
  owes nothing.
- IV novembre has its own article, without that comma: a suspension from
  Monday 2 to Wednesday 4 with the rest on Wednesday keeps the day of art.
  128 c. 4.
- "la integrazione delle indennità corrisposte dagli Istituti medesimi fino a
  raggiungere il cento per cento della retribuzione giornaliera": sick from
  Sunday 1 to Wednesday 4 November, the fourth day is a whole day; so is the
  4 November of an injury of 31 October.
- "la retribuzione per le ore di servizio effettivamente prestato senza
  alcuna maggiorazione": eight hours of Wednesday 4 November are 78.87
  (small hotels 78.56), without the 20% of art. 220 (15.77); the same hours on
  8 December have it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    HolidayWorkEvent,
    InpsSicknessBase,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import Weekday, WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import MAIN, SMALL, run

_CCNLS = pytest.mark.parametrize("ccnl", [MAIN, SMALL])
_MONTH = {MAIN: Decimal("1695.69"), SMALL: Decimal("1688.98")}
_DAY = {MAIN: Decimal("65.22"), SMALL: Decimal("64.96")}
_NOTICE = "holiday_absence_reason_unstated"


def _suspended(
    ccnl: str, first: int, reason: str | None, rest: Weekday = Weekday.SUNDAY
) -> tuple[Decimal, bool]:
    """Suspend the worker for three days of November from ``first``.

    Returns:
        The pay of the holidays not worked and whether the notice is there.
    """
    event = AbsenceEvent(
        date(2026, 11, first),
        Decimal(16),
        end_date=date(2026, 11, first + 2),
        working_days=2,
        reason=reason,
    )
    result = run("regular", 11, ccnl=ccnl, events=(event,), weekly_rest_day=rest)
    paid = [i.amount for i in result.pay_items if "sunday_holiday" in i.item_id]
    return sum(paid, Decimal(0)), _NOTICE in {i.code for i in result.issues}


@_CCNLS
def test_a_holiday_in_a_disciplinary_suspension_owes_nothing(ccnl: str) -> None:
    """Ognissanti on the Sunday of the suspension is not paid."""
    assert _suspended(ccnl, 1, "disciplinary_suspension") == (Decimal(0), False)


@_CCNLS
def test_an_absence_for_another_reason_keeps_the_holiday(ccnl: str) -> None:
    """Without a reason the day is paid too, with a notice."""
    assert _suspended(ccnl, 1, "unpaid_leave") == (_DAY[ccnl], False)
    assert _suspended(ccnl, 1, None) == (_DAY[ccnl], True)


@_CCNLS
def test_the_fourth_of_november_stays_owed(ccnl: str) -> None:
    """Art. 128 has no comma on the suspension: its rest day stays paid."""
    paid, _ = _suspended(ccnl, 2, "disciplinary_suspension", Weekday.WEDNESDAY)
    assert paid == _DAY[ccnl]


@_CCNLS
def test_the_fourth_of_november_in_a_sickness_is_a_whole_day(ccnl: str) -> None:
    """The indemnity and the share of the employer reach the day of pay."""
    base = InpsSicknessBase(
        theoretical_pay=_MONTH[ccnl], recurring_annual=Decimal(0), paid_days=26
    )
    episode = SicknessEpisode(
        "s",
        date(2026, 11, 1),
        date(2026, 11, 4),
        inps_recognized=True,
        inps_base=base,
    )
    result = run(
        "regular",
        11,
        ccnl=ccnl,
        events=(episode,),
        employment={"category": WorkerCategory.OPERAIO},
    )
    paid = [
        i.amount for i in result.pay_items if i.item_id.endswith(("_inps", "_intg"))
    ]
    assert sum(paid) == _DAY[ccnl]


@_CCNLS
def test_the_fourth_of_november_in_a_work_injury_is_a_whole_day(ccnl: str) -> None:
    """Hurt on 31 October: the INAIL indemnity of the day reaches a day."""
    result = run(
        "regular",
        11,
        ccnl=ccnl,
        events=(WorkInjuryEvent(date(2026, 10, 31), date(2026, 11, 4)),),
        employment={"category": WorkerCategory.OPERAIO},
    )
    due = ("_inail", "_intg")
    paid = [i.amount for i in result.pay_items if i.item_id.endswith(due)]
    assert sum(paid) == _DAY[ccnl]


@pytest.mark.parametrize(
    ("ccnl", "month", "day", "hours", "premium"),
    [
        (MAIN, 11, 4, "78.87", "0"),
        (SMALL, 11, 4, "78.56", "0"),
        (MAIN, 12, 8, "78.87", "15.77"),
        (SMALL, 12, 8, "78.56", "15.71"),
    ],
)
def test_the_hours_of_the_fourth_of_november_have_no_premium(
    ccnl: str, month: int, day: int, hours: str, premium: str
) -> None:
    """The hours are paid apart; the 20% is of the days of art. 127."""
    event = HolidayWorkEvent(date(2026, month, day), hours=Decimal(8))
    result = run("regular", month, ccnl=ccnl, events=(event,))
    paid = [i.amount for i in result.pay_items if "_evt0" in i.item_id]
    assert sum(paid) == Decimal(hours) + Decimal(premium)
