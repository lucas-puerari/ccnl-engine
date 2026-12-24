"""The bound of a month whose day is worth 100 to the 15th and 50 from the 16th.

November 2026, Mondays to Fridays: ten days before the change, eleven after.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.absence.insured.rules import MonthPay
from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.absence.month.room.models import StretchQuota
from ccnl_engine.absence.month.room.quota.rules import changed_limit, day_quota
from ccnl_engine.compensation.element.types import MonthlyPayChain
from ccnl_engine.sickness.term.rules import DailyQuota

_DAYS = tuple(d for d in (date(2026, 11, n) for n in range(1, 31)) if d.weekday() < 5)
_STRETCHES = (
    StretchQuota(date(2026, 11, 1), Decimal(100)),
    StretchQuota(date(2026, 11, 16), Decimal(50)),
)


@pytest.mark.parametrize(
    ("first", "last", "paid", "pay", "expected"),
    [
        # Absent before the change: eleven days left at 50.
        (0, 10, 11, 1600, 1050),
        # Absent after it: ten days left at 100.
        (10, 21, 10, 1600, 600),
        # The pay of the month is short of its days: the ten days absent stay whole.
        (0, 10, 11, 1200, 1000),
        # Twelve days absent of 21: the ten highest, all at 100.
        (0, 12, 9, 1000, 1000),
        # The ten highest of eleven at 50.
        (10, 21, 10, 1200, 500),
        # A clause leaves one quota: the highest of the days left.
        (5, 21, 1, 1600, 1500),
        (0, 20, 1, 1600, 1550),
        # No day left.
        (0, 21, 0, 1600, 1600),
    ],
)
def test_the_most_a_changed_month_deducts(
    first: int, last: int, paid: int, pay: int, expected: int
) -> None:
    """The pay less the quotas of the days left, or the absent days to half."""
    absent = _DAYS[first:last]
    left = tuple(day for day in _DAYS if day not in absent)

    found = changed_limit(Decimal(pay), _STRETCHES, absent, left, paid)

    assert found == Decimal(expected)


def test_the_deduction_is_never_above_the_pay() -> None:
    """Ten days at 100 in a month that pays 900."""
    found = changed_limit(Decimal(900), _STRETCHES, _DAYS[:10], _DAYS[10:], 11)

    assert found == Decimal(900)


@pytest.mark.parametrize(
    ("method", "divisor", "expected"),
    [(DailyDivisorMethod.BY_26, 26, "100"), (DailyDivisorMethod.BY_HOURLY, 173, "0")],
)
def test_the_quota_of_a_day(
    method: DailyDivisorMethod, divisor: int, expected: str
) -> None:
    """2,600 over 26; none for a CCNL that deducts by the hour."""
    pay = MonthPay(
        MonthlyPayChain(Decimal(2600), Decimal(0), ()),
        DailyQuota(method, Decimal(divisor)),
        2,
        Decimal(0),
    )

    assert day_quota(pay) == Decimal(expected)
