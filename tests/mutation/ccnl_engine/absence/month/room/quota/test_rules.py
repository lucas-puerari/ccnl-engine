"""The bound of a month whose day is worth 100 to the 15th and 50 from the 16th.

November 2026, Mondays to Fridays: ten days before the change, eleven after.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.absence.insured.rules import MonthPay
from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.absence.month.room.models import StretchQuota
from ccnl_engine.absence.month.room.quota.rules import changed_limit, day_quota
from ccnl_engine.compensation.element.types import MonthlyPayChain
from ccnl_engine.sickness.term.rules import DailyQuota

if TYPE_CHECKING:
    from ccnl_engine.working_time.hourly.policies import HourlyTerms

_HOURLY = DailyQuota(DailyDivisorMethod.BY_HOURLY, Decimal(130), Decimal(8))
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
    ("paid", "pay", "expected"),
    [
        # Half a day left: 50 of the highest quota.
        ("0.5", 1600, 1550),
        # Two days and a half before the change.
        ("2.5", 1600, 1350),
        # Ten at 100 and one and a half at 50.
        ("11.5", 1600, 525),
        # More days than the month has: the pay less all of them.
        ("30", 2000, 450),
    ],
)
def test_the_hours_worked_keep_a_part_of_a_day(
    paid: str, pay: int, expected: int
) -> None:
    """Absences of hours from 26 to 30 November: every day of the month may be paid."""
    found = changed_limit(Decimal(pay), _STRETCHES, _DAYS[18:], _DAYS, Decimal(paid))

    assert found == Decimal(expected)


def test_the_days_of_the_hours_count_once_in_half_of_the_month() -> None:
    """All 21 days in an absence of hours: ten at 100, not the 15 of 42 halved."""
    found = changed_limit(Decimal(1600), _STRETCHES, _DAYS, _DAYS, Decimal(21))

    assert found == Decimal(1000)


@pytest.mark.parametrize(
    ("quota", "part_time", "expected"),
    [
        (DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)), False, "100"),
        (DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)), True, "100"),
        (_HOURLY, False, "160"),
        (_HOURLY, True, "0"),
    ],
)
def test_the_quota_of_a_day(quota: DailyQuota, part_time: bool, expected: str) -> None:
    """2,600 over 26, or 8 hours over 130; none for the day of a part-time worker."""
    pay = MonthPay(MonthlyPayChain(Decimal(2600), Decimal(0), ()), quota, 2, Decimal(0))
    terms = cast("HourlyTerms", SimpleNamespace(part_time=part_time))

    assert day_quota(pay, terms) == Decimal(expected)
