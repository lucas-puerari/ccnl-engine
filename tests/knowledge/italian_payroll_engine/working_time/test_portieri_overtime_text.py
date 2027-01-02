"""Portieri, arts. 53 c. 2 and 72 c. 2 (PDF pp. 44 and 52): daytime overtime.

"Il lavoro straordinario diurno è retribuito con la normale paga oraria
maggiorata del 15%, se trattasi di ore straordinarie fino alla nona ora
giornaliera e del 20% dalla decima ora giornaliera straordinaria compresa in
poi": the hours of the day are the ordinary ones too.  By hand, EUR 10 an
hour, three hours of overtime:

- after 8 hours of work: one hour at 11.50, two at 12.00, 35.50;
- after 9: three at 12.00, 36.00;
- after 6 (a permit of two hours): three at 11.50, 34.50;
- one hour after 8, then two hours on the same date: 11.50 and 24.00;
- not stated: 34.50, and the run says which tier it leaves out.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import OvertimeEvent, ShiftKind, ShiftWorkEvent
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from tests.knowledge.italian_payroll_engine.portieri_cases import item, month
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 3, 10)


def _event(hours: int, before: int | None) -> OvertimeEvent:
    stated = None if before is None else Decimal(before)
    return OvertimeEvent(_DAY, Decimal(hours), Decimal(10), daily_hours_before=stated)


def _run(level: str, *events: OvertimeEvent) -> tuple[list[Decimal], PeriodResult]:
    result = regular_period(
        month=3,
        employment=Employment(
            ccnl_id="portieri-fabbricati-confedilizia",
            level_code=level,
            contract_type=Permanent(),
            seniority=new_hire(),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
            roles=frozenset(),
        ),
        events=events,
    )
    paid = {i.item_id: i.amount for i in result.pay_items}
    return [paid[f"2026-03-regular_evt{n}"] for n in range(len(events))], result


def _left_out(result: PeriodResult) -> bool:
    return "overtime_tier_not_applied" in {i.code for i in result.issues}


@pytest.mark.census("portieri-fabbricati-confedilizia")
@pytest.mark.parametrize("level", ["A1", "D1"])
@pytest.mark.parametrize(
    ("before", "amount"), [(8, "35.50"), (9, "36.00"), (6, "34.50")]
)
def test_the_tenth_hour_of_the_day_is_paid_at_twenty(
    level: str, before: int, amount: str
) -> None:
    """Three hours after ``before`` hours of work, no tier left out."""
    paid, result = _run(level, _event(3, before))

    assert paid == [Decimal(amount)]
    assert not _left_out(result)


@pytest.mark.parametrize("level", ["A1", "D1"])
def test_the_second_event_of_the_date_follows_the_first(level: str) -> None:
    """The hours are stated once: the second event starts at the tenth."""
    paid, result = _run(level, _event(1, 8), _event(2, None))

    assert paid == [Decimal("11.50"), Decimal("24.00")]
    assert not _left_out(result)


@pytest.mark.parametrize("day", [_DAY, date(2026, 3, 15)], ids=["tuesday", "sunday"])
def test_without_the_hours_of_the_day_the_first_tier_is_paid(day: date) -> None:
    """The contracted hours do not say the hours worked: 15% and the notice.

    Daytime overtime on a Sunday does not say it is all the work of the day.
    """
    paid, result = _run("A1", replace(_event(3, None), event_date=day))

    assert paid == [Decimal("34.50")]
    assert _left_out(result)


@pytest.mark.census("portieri-fabbricati-confedilizia")
@pytest.mark.parametrize(
    ("level", "amount"),
    [("A1", "73.15"), ("A2", "68.58"), ("C3", "124.57"), ("D1", "95.72")],
    ids=["porter", "porter-with-lodging", "office", "other-worker"],
)
def test_the_hour_of_each_profile(level: str, amount: str) -> None:
    """Art. 117 (p. 72): the month over 195, 208 or 173; ten hours more.

    15% (arts. 53 and 72), 20% for a C3 (art. 63).

    1,240.42 / 195 and / 208, 1,795.94 / 173 and 1,439.90 / 173, hired in the month.
    """
    hired = date(2026, 3, 1)

    result = month(
        level,
        3,
        OvertimeEvent(_DAY, Decimal(10)),
        employment_period=EmploymentPeriod(hired),
    )

    assert item(result, "2026-03-regular_evt0") == Decimal(amount)


@pytest.mark.census("portieri-fabbricati-confedilizia")
def test_a_month_of_rotating_shifts() -> None:
    """Art. 44 c. 9 (p. 42): 27% of the monthly salario, 0.27 x 1,240.42 = 334.91."""
    shift = ShiftWorkEvent(_DAY, hours=Decimal(208), kind=ShiftKind.NIGHT)

    result = month("A2", 3, shift)

    assert item(result, "2026-03-regular_evt0") == Decimal("334.91")
