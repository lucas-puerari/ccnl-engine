"""Concia: minimum, quadri function, hour, overtime, Sunday holiday, notice.

Renewal of 7 March 2024, Allegato 1 (PDF p. 14): C1 minimum 2,234.82 from
1 January 2026.  CCNL 2021: arts. 45-46 (p. 65) EDR 10.33 and
"indennità di funzione per i Quadri pari a € 25,82 mensili", which is not
part of the "paga mensile"; art. 50 (p. 69) hour 1/173 and, for a holiday on
a Sunday (art. 38, p. 60), day 1/25; art. 35 (p. 58) night shift 37%,
weekday overtime 15% up to the 48th hour, then 25% the first and 35% the
next; art. 83 (p. 88) operai "preavviso di 6 giorni per anzianità
ininterrotta fino ad un anno e di 15 giorni per anzianità superiori".

D2 in 2026: 2,041.99 + 10.33 = 2,052.32.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, ShiftKind, ShiftWorkEvent
from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.support import regular_period
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_CONCIA = "concia-unic"
_DAY = date(2026, 3, 10)
pytestmark = pytest.mark.census("concia-unic")


def test_the_minimum_of_c1() -> None:
    """The payslip of January 2026."""
    result = regular_period(ccnl_id=_CONCIA, level_code="C1", month=1)

    assert amounts(result, "base_salary") == [Decimal("2234.82")]


@pytest.mark.parametrize(
    ("level", "allowances"),
    [("A", ["10.33", "25.82"]), ("B2", ["10.33"])],
    ids=["quadro", "impiegato"],
)
def test_the_function_allowance_of_the_quadri(
    level: str, allowances: list[str]
) -> None:
    """EDR for everybody, the function allowance for level A alone."""
    result = regular_period(ccnl_id=_CONCIA, level_code=level, month=1)

    assert sorted(amounts(result, "allowance")) == [Decimal(a) for a in allowances]


def test_the_hour_is_a_173rd() -> None:
    """Eight night-shift hours: 2,052.32 / 173 x 8 x 37% = 35.11."""
    event = ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT)
    result = regular_period(ccnl_id=_CONCIA, level_code="D2", month=3, events=(event,))
    paid = [i.amount for i in result.pay_items if "_evt0" in i.item_id]

    assert paid == [Decimal("35.11")]


@pytest.mark.parametrize(
    ("before", "pay"),
    [("45", "23.00"), ("47", "24.00"), ("48", "26.00"), ("49", "27.00")],
    ids=["46th-47th", "48th-49th", "49th-50th", "50th-51st"],
)
def test_the_weekday_overtime_tiers(before: str, pay: str) -> None:
    """Two hours at 10.00: 11.50 each to the 48th, 12.50 the 49th, then 13.50."""
    event = OvertimeEvent(
        _DAY, Decimal(2), Decimal(10), weekly_hours_before=Decimal(before)
    )
    result = regular_period(ccnl_id=_CONCIA, level_code="D2", month=3, events=(event,))
    paid = [i.amount for i in result.pay_items if "_evt0" in i.item_id]

    assert sum(paid, Decimal(0)) == Decimal(pay)


@pytest.mark.parametrize(
    ("level", "quota"),
    [("D2", "82.09"), ("D1", "87.04"), ("A", "117.92")],
    ids=["d2", "d1-with-ipo", "quadro-without-function"],
)
def test_the_holiday_on_a_sunday_is_a_25th(level: str, quota: str) -> None:
    """1 November 2026.  D1 adds the IPO 123.67; A: (2,937.60 + 10.33) / 25."""
    result = regular_period(ccnl_id=_CONCIA, level_code=level, month=11)
    paid = [i.amount for i in result.pay_items if "sunday_holiday" in i.item_id]

    assert paid == [Decimal(quota)]


@pytest.mark.parametrize(("month", "quotas"), [(3, []), (4, [Decimal("82.09")])])
def test_easter_sunday_earns_one_daily_quota(month: int, quotas: list[Decimal]) -> None:
    """Art. 39: Easter falls on 5 April 2026; D2 (2,041.99 + 10.33) / 25."""
    result = regular_period(ccnl_id=_CONCIA, level_code="D2", month=month)

    assert [
        i.amount for i in result.pay_items if "sunday_holiday" in i.item_id
    ] == quotas


@pytest.mark.parametrize(
    ("hired", "cause", "reason", "amount"),
    [
        (
            date(2025, 11, 1),
            TerminationCause.DISMISSAL,
            "notice_indemnity_due",
            "444.67",
        ),
        (
            date(2025, 3, 1),
            TerminationCause.RESIGNATION,
            "notice_withheld_from_worker",
            "1111.67",
        ),
    ],
    ids=["six-days", "fifteen-days"],
)
def test_the_notice_of_the_operai(
    hired: date, cause: TerminationCause, reason: str, amount: str
) -> None:
    """D2 with the rateo of the 13th: 2,052.32 x 13/12 / 30 x 6 or 15."""
    leaver = Leaver(_CONCIA, "D2", hired, WorkerCategory.OPERAIO)
    owed = decision(terminate(leaver, date(2026, 10, 16), cause), reason)

    assert owed.amount == Decimal(amount)
