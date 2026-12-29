"""Multiservizi: the paid leaves of the month, by hand.

Level 2 full time in March 2026: ANIP 1,303.50, cooperative 1,343.50; a day is
a 22nd, an hour a 173rd.  A leave the CCNL pays leaves the month whole, and the
test states what the same days take off without a right to pay.  Text of 31 May
2011 (CNEL 105782), confirmed by the text of 8 June 2021:

- art. 35 (p. 54): "una giornata di permesso retribuita" for a birth, "un
  permesso retribuito di 3 giorni" for a bereavement and "5 giorni, di cui 3
  retribuiti" out of the province; "un congedo di 15 giorni lavorativi" for a
  marriage, "15 giorni di calendario" for who was hired from 1 June 2001: from 9
  March, to the 27th or to the 23rd, 15 working days or 11;
- art. 35: INPS, whose share the firm would take off, owes a marriage allowance
  in industry and craft alone, not in the terziario of these firms;
- art. 36 (p. 56): study permits, "150 ore pro capite per triennio";
- art. 37 (p. 56): two days for each university exam, five, eight and ten for
  the three school diplomas;
- art. 61 (p. 77): the union leaders of the firm, 10 hours a month;
- art. 31 (2021 text, p. 48): of the overtime put in the bank of the hours the
  "relative maggiorazioni" alone are paid, the hours are rested;
- Allegato 8 (2021 text, p. 122): the training of an apprentice out of the shift
  is paid "con retribuzione normale ordinaria".
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    OvertimeEvent,
    OvertimeKind,
    StudyPermitEvent,
    StudyPermitKind,
    TrainingHoursEvent,
)
from italian_payroll_engine.inputs import Apprentice, WeeklyHours
from tests.knowledge.italian_payroll_engine.multiservizi_cases import (
    ANIP,
    COOP,
    OPERAIO,
    event_pay,
    month,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import amount as amount_of

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = [
    pytest.mark.census("multiservizi-anip"),
    pytest.mark.census("multiservizi-cooperative-confapi"),
]

_MONTH = {ANIP: Decimal("1303.50"), COOP: Decimal("1343.50")}
#: Twenty hours of forty, each element to the cent: 389.61 + 256.98 + 5.17 and
#: 409.61 + 256.98 + 5.17.
_HALF = {ANIP: Decimal("651.76"), COOP: Decimal("671.76")}


def _unpaid(last: int, days: int) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 3, 9),
        Decimal(8 * days),
        end_date=date(2026, 3, last),
        working_days=days,
        suspends_accrual=False,
        no_pay_due=False,
    )


@pytest.mark.parametrize(
    ("last", "days", "anip", "cooperative"),
    [
        (9, 1, "59.25", "61.07"),
        (11, 3, "177.75", "183.20"),
        (27, 15, "888.75", "916.02"),
        (23, 11, "651.75", "671.75"),
        (10, 2, "118.50", "122.14"),
        (13, 5, "296.25", "305.34"),
        (18, 8, "474.00", "488.55"),
        (20, 10, "592.50", "610.68"),
    ],
    ids=[
        "birth",
        "bereavement",
        "marriage-hired-before-june-2001",
        "marriage",
        "university-exam",
        "primary-diploma",
        "lower-secondary-diploma",
        "upper-secondary-diploma",
    ],
)
def test_a_paid_leave_keeps_the_month_whole(
    last: int, days: int, anip: str, cooperative: str
) -> None:
    """The month is paid whole; the same days without a right are deducted."""
    for ccnl, value in ((ANIP, anip), (COOP, cooperative)):
        assert month(ccnl).period_gross == _MONTH[ccnl]
        deducted = event_pay(month(ccnl, 3, "2", OPERAIO, _unpaid(last, days)))
        assert deducted == [Decimal(value)]


def test_the_two_unpaid_days_of_a_far_bereavement() -> None:
    """Five days of leave, three paid: two 22nds off the month."""
    for ccnl, value in ((ANIP, "118.50"), (COOP, "122.14")):
        days = replace(_unpaid(10, 2), no_pay_due=True)
        assert event_pay(month(ccnl, 3, "2", OPERAIO, days)) == [Decimal(value)]


def test_the_hours_of_the_union_leaders_keep_the_month_whole() -> None:
    """Five hours on two dates: 1,303.50 / 173 x 10 = 75.35, cooperative 77.66."""
    hours = AbsenceEvent(
        date(2026, 3, 10),
        Decimal(10),
        end_date=date(2026, 3, 11),
        no_pay_due=False,
    )
    for ccnl, value in ((ANIP, "75.35"), (COOP, "77.66")):
        assert month(ccnl).period_gross == _MONTH[ccnl]
        assert event_pay(month(ccnl, 3, "2", OPERAIO, hours)) == [Decimal(value)]


@pytest.mark.parametrize("ccnl", [ANIP, COOP], ids=["anip", "cooperative"])
def test_the_study_permits_keep_the_month_whole(ccnl: str) -> None:
    """150 hours in three years, a part-timer's too; the 151st is refused."""

    def study(before: int, **worker: Any) -> PeriodResult:  # noqa: ANN401
        permit = StudyPermitEvent(
            date(2026, 3, 10),
            StudyPermitKind.RIGHT_TO_STUDY,
            Decimal(30),
            Decimal(before),
        )
        return month(ccnl, 3, "2", OPERAIO, permit, **worker)

    assert study(120).period_gross == _MONTH[ccnl]
    half = study(
        120,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    assert half.period_gross == _HALF[ccnl]
    with pytest.raises(InvalidInputError, match="150"):
        study(121)


@pytest.mark.parametrize(
    ("ccnl", "amount"),
    [(ANIP, "42.93"), (COOP, "44.21")],
    ids=["anip", "cooperative"],
)
def test_the_training_of_an_apprentice_out_of_the_shift(ccnl: str, amount: str) -> None:
    """Six plain hours at level 1, the level of the apprentice.

    ANIP 714.87 + 512.71 + 10.33 = 1,237.91, / 173 x 6 = 42.93; cooperative
    751.57 + 512.71 + 10.33 = 1,274.61, 44.21.
    """
    training = TrainingHoursEvent(date(2026, 3, 10), Decimal(6))
    apprentice = Apprentice(months_elapsed=6, hired_on_unemployment_benefit=False)

    result = month(ccnl, 3, "2", OPERAIO, training, contract_type=apprentice)

    assert amount_of(result, "_training") == Decimal(amount)


@pytest.mark.parametrize(
    ("ccnl", "banked", "paid"),
    [(ANIP, "7.47", "37.61"), (COOP, "7.71", "38.77")],
    ids=["anip", "cooperative"],
)
def test_the_overtime_of_the_bank_is_paid_its_premium(
    ccnl: str, banked: str, paid: str
) -> None:
    """Four hours past the 45th by day, 25% of a base hour each.

    ANIP 1,293.17 / 173 x 4 x 0.25 = 7.47, cooperative 1,333.17 and 7.71; not
    banked, the global hours too, 1,303.50 / 173 x 4 = 30.14 and 31.06.
    """
    day, hours = date(2026, 3, 14), Decimal(4)
    for in_bank, value in ((True, banked), (False, paid)):
        overtime = OvertimeEvent(day, hours, kind=OvertimeKind.WEEKDAY, banked=in_bank)
        result = month(ccnl, 3, "2", OPERAIO, overtime)
        assert sum(event_pay(result)) == Decimal(value)
