"""2023 replacement pp. 40-41: ten working days of mandatory paternity leave.

Level 4 April 2026 minimum EUR 1468.88. Ten days off the pay: 1468.88 x
10 / 26 = EUR 564.95; INPS pays 1468.88 x 14 / 12 x 10 / 30 = EUR 571.23.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import PaternityLeaveEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_ten_working_days_of_paternity_leave() -> None:
    """The signed 2023 text counts ten full days, not ten calendar days."""
    days = tuple(date(2026, 4, d) for d in (1, 2, 3, 6, 7, 8, 9, 10, 13, 14))
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=4),
            payment_date=date(2026, 4, 27),
            ccnl_id="vigilanza-privata-assiv",
            level_code="4",
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(PaternityLeaveEvent(days),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    (decision,) = (d for d in result.decisions if d.capability == "paternity_leave")
    assert decision.inputs["deduction"] == Decimal("564.95")
    assert decision.inputs["indemnity"] == Decimal("571.23")
