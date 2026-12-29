"""2013 art. 85, signed PDF p. 61: a holiday inside ferie adds a daily quota."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


@pytest.mark.parametrize(("week_days", "expected"), [(5, "56.50"), (6, "0")])
def test_two_days_of_ferie_follow_the_working_week(
    week_days: int, expected: str
) -> None:
    """2013 art. 85 p. 61: Fri plus Tue crosses Monday only in a five-day week."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=4),
            payment_date=date(2026, 4, 27),
            ccnl_id="vigilanza-privata-assiv",
            level_code="4",
            full_time_week_days=week_days,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1)),
            events=(LeaveTakenEvent(date(2026, 4, 3), LeaveBucket.FERIE, Decimal(2)),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert sum(
        (item.amount for item in result.pay_items if "further_holiday" in item.item_id),
        Decimal(0),
    ) == Decimal(expected)


def test_easter_monday_inside_ferie_adds_one_daily_quota() -> None:
    """Leave 3, 4 and 7 April crosses 6 April: EUR 1,468.88/26 = EUR 56.50."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=4),
            payment_date=date(2026, 4, 27),
            ccnl_id="vigilanza-privata-assiv",
            level_code="4",
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1)),
            events=(LeaveTakenEvent(date(2026, 4, 3), LeaveBucket.FERIE, Decimal(3)),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert sum(
        (item.amount for item in result.pay_items if "further_holiday" in item.item_id),
        Decimal(0),
    ) == Decimal("56.50")
