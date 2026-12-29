"""2013 art. 72, PDF p. 55: missed daily rest recovered after 30 days.

Two hours recovered late by a level-4 worker in April 2026 pay only
2 x 40% x (EUR 1,468.88 / 173) = EUR 6.79 on top of the monthly pay.
The ordinary wage already includes the recovered hours. If recovered within
30 days, no indemnity event is due; the caller records the recovery date.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_two_late_hours_pay_forty_percent_only() -> None:
    """The two recovered hours are already within the ordinary monthly pay."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=4),
            payment_date=date(2026, 4, 27),
            ccnl_id="vigilanza-privata-assiv",
            level_code="4",
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1)),
            events=(
                OvertimeEvent(
                    date(2026, 4, 8),
                    Decimal(2),
                    kind=OvertimeKind.DAILY_REST_LATE_RECOVERY,
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal("6.79")
