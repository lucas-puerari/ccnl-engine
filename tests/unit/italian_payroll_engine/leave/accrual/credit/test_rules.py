"""The share of a twelfth a month fraction credits under each month rule."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.leave.accrual.credit.rules import month_credit
from italian_payroll_engine.leave.accrual.models import MonthService
from italian_payroll_engine.leave.types import MonthCredit

_EITHER = MonthCredit.TWENTY_SIXTHS_OR_CUMULATED


@pytest.mark.parametrize(
    ("rule", "service", "before", "expected"),
    [
        # 3 days, 3 worked: 3/26 against no new rateo; the days add up.
        (_EITHER, MonthService(3, 31, working=3), 0, (Decimal(3) / 26, 3)),
        # 16 days, 14 worked: the cumulated rateo beats 14/26.
        (_EITHER, MonthService(16, 30, working=14), 0, (Decimal(1), 16)),
        # 3 more days on 16 summed: 19 reach no new rateo, 3/26 is higher.
        (_EITHER, MonthService(3, 31, working=3), 16, (Decimal(3) / 26, 19)),
        # 27 working days are at most one month.
        (_EITHER, MonthService(29, 31, working=27), 0, (Decimal(1), 29)),
        (MonthCredit.CUMULATED, MonthService(3, 31, working=3), 0, (Decimal(0), 3)),
        (MonthCredit.CUMULATED, MonthService(15, 31, working=13), 0, (Decimal(1), 15)),
        (
            MonthCredit.TWENTY_SIXTHS,
            MonthService(3, 31, working=3),
            5,
            (Decimal(3) / 26, 5),
        ),
        # The days served over those of the month, Sundays included.
        (
            MonthCredit.CALENDAR_DAYS,
            MonthService(15, 30, working=13),
            5,
            (Decimal("0.5"), 5),
        ),
        (MonthCredit.CALENDAR_DAYS, MonthService(0, 30), 0, (Decimal(0), 0)),
        # 8 of the 22 days from Monday to Friday, whatever the calendar ones.
        (
            MonthCredit.WEEKDAYS_SHARE,
            MonthService(12, 30, working=10, weekdays=8, month_weekdays=22),
            5,
            (Decimal(8) / 22, 5),
        ),
    ],
    ids=[
        "either-26ths",
        "either-cumulated",
        "either-summed",
        "either-cap",
        "cumulated-short",
        "cumulated-half",
        "26ths",
        "calendar-days",
        "calendar-no-day",
        "weekdays",
    ],
)
def test_month_fraction_credit(
    rule: MonthCredit,
    service: MonthService,
    before: int,
    expected: tuple[Decimal, int],
) -> None:
    """The fraction credits by its rule; a cumulating rule keeps the days summed."""
    credited, exact, summed = month_credit(rule, service, before)

    assert (credited, summed) == expected
    assert exact is True


def test_a_whole_month_credits_one() -> None:
    """A whole month credits a twelfth under every rule, the days kept."""
    assert month_credit(_EITHER, MonthService(31, 31, working=27), 4) == (
        Decimal(1),
        True,
        4,
    )
