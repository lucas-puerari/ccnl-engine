"""D.Lgs. 81/2015 art. 7 c. 2: the leave of a part time by months.

The treatment of a part time is cut in proportion to the work: a worker employed
all the year who works from January to June matures leave in those months alone.
Turismo Federalberghi, level 4: 26 days of ferie a year (art. 129 c. 1, PDF p. 124), a
twelfth a month, 26 / 12 = 2.1666... in June and nothing in August.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_FIRST_HALF = WorkPattern(months=frozenset(range(1, 7)))


@pytest.mark.parametrize(
    ("month", "pattern", "twelfths"),
    [
        pytest.param(6, _FIRST_HALF, 26, id="worked"),
        pytest.param(8, _FIRST_HALF, 0, id="not-worked"),
        pytest.param(8, None, 26, id="every-month"),
    ],
)
def test_a_month_not_worked_matures_no_leave(
    month: int, pattern: WorkPattern | None, twelfths: int
) -> None:
    """The ferie and the permits of August stay at zero for the pattern."""
    result = run("regular", month, employment={"work_pattern": pattern})
    leave = result.closing_state.accrual.leave

    ferie = leave.balance(LeaveBucket.FERIE, 2026)
    assert ferie.accrued_twelfths == Decimal(twelfths)
    permits = [b for b in leave.balances if b.bucket is not LeaveBucket.FERIE]
    assert permits
    assert all((b.accrued_twelfths > 0) is (twelfths > 0) for b in permits)


@pytest.mark.parametrize(
    ("hours", "pattern", "day"),
    [
        pytest.param(40, _FIRST_HALF, 8, id="hours-of-the-months-worked"),
        pytest.param(20, None, 4, id="average-of-the-year"),
    ],
)
def test_the_two_ways_to_state_half_a_year_mature_the_same_hours(
    hours: int, pattern: WorkPattern | None, day: int
) -> None:
    """Half of 26 days and of 104 hours of permits a year, cut once.

    40 hours a week from January to June are 13 days of 8 hours; their average,
    20 hours a week with no months stated, 26 days of 4 hours: 104 both ways.
    """
    facts = {
        "weekly_hours": WeeklyHours(Decimal(hours)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
        "work_pattern": pattern,
    }
    twelfths = {LeaveBucket.FERIE: Decimal(0), LeaveBucket.ROL: Decimal(0)}
    for month in range(1, 13):
        leave = run("regular", month, employment=facts).closing_state.accrual.leave
        for bucket in twelfths:
            twelfths[bucket] += leave.balance(bucket, 2026).accrued_twelfths

    assert twelfths[LeaveBucket.FERIE] / 12 * day == Decimal(104)
    assert twelfths[LeaveBucket.ROL] / 12 == Decimal(52)


def _day_off(hours: int, day: int) -> Decimal:
    result = run(
        "regular",
        3,
        events=(
            AbsenceEvent(
                date(2026, 3, 11), Decimal(day), working_days=1, no_pay_due=True
            ),
        ),
        employment={
            "weekly_hours": WeeklyHours(Decimal(hours)),
            "full_time_weekly_hours": WeeklyHours(Decimal(40)),
            "work_pattern": _FIRST_HALF,
        },
    )
    return sum(
        (i.amount for i in result.pay_items if i.kind == "absence_deduction"),
        Decimal(0),
    )


def test_a_day_off_in_a_month_of_full_weeks_takes_a_twenty_sixth() -> None:
    """The months not worked change no week worked: 1,660.69 / 26 = 63.87."""
    assert _day_off(40, 8) == Decimal("63.87")


def test_a_day_off_of_shorter_weeks_beside_the_months_is_refused() -> None:
    """20 hours in the months worked: the pattern does not say on how many days."""
    with pytest.raises(MissingRuleError, match="the day of a vertical part time"):
        _day_off(20, 4)
