"""The minimum of the month of a worker paid the hours of the calendar.

UniEmens, technical document 4.33 p. 55, ``<GiorniRetribuiti>``: the days for
which the pay is due "per ciascuna settimana": the Mondays to Saturdays, 24 in
February 2026 and 27 in July.  INPS circ. 6/2026: 58.13 a day, 8.72 an hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.contribution.minimum_base.models import (
    HourlyMinimum,
    MinimumBaseRule,
    MonthPosition,
)
from italian_payroll_engine.contribution.minimum_base.results import MinimumBaseReason
from italian_payroll_engine.contribution.minimum_base.rules import resolve_minimum_base

_D = Decimal
_RULE = MinimumBaseRule(
    daily=_D("58.13"),
    week_days=6,
    monthly_days=26,
    hourly=(HourlyMinimum(full_time_weekly_hours=_D(40), amount=_D("8.72")),),
)


@pytest.mark.parametrize(
    ("first", "last", "base", "days"),
    [
        (date(2026, 2, 1), date(2026, 2, 28), "1395.12", 24),
        (date(2026, 7, 1), date(2026, 7, 31), "1569.51", 27),
    ],
)
def test_the_days_of_the_month(first: date, last: date, base: str, days: int) -> None:
    """24 or 27 days, where a worker paid by the month has 26."""
    position = MonthPosition(
        month_pay=_D("1300.00"), span=(first, last), counted_hours=_D(160)
    )

    found = resolve_minimum_base(_RULE, _D("1300.00"), position)

    assert found.reason is MinimumBaseReason.RAISED_TO_MINIMUM
    assert (found.base, found.bound, found.days) == (_D(base), _D(base), days)


def test_the_hours_of_a_part_time() -> None:
    """90.67 hours paid: 90.67 x 8.72 = 790.64."""
    position = MonthPosition(
        month_pay=_D("700.00"),
        span=(date(2026, 4, 1), date(2026, 4, 30)),
        counted_hours=_D("90.67"),
        weekly_hours=_D(20),
        full_time_weekly_hours=_D(40),
    )

    found = resolve_minimum_base(_RULE, _D("700.00"), position)

    assert found.reason is MinimumBaseReason.RAISED_TO_MINIMUM
    assert (found.base, found.bound, found.hours) == (
        _D("790.64"),
        _D("790.64"),
        _D("90.67"),
    )


def test_a_part_time_of_part_of_a_month_without_its_hours() -> None:
    """Not counted: the hours of the days employed are not known."""
    position = MonthPosition(
        month_pay=_D("300.00"),
        span=(date(2026, 4, 13), date(2026, 4, 30)),
        weekly_hours=_D(20),
        full_time_weekly_hours=_D(40),
    )

    found = resolve_minimum_base(_RULE, _D("300.00"), position)

    assert found.reason is MinimumBaseReason.PARTIAL_MONTH
