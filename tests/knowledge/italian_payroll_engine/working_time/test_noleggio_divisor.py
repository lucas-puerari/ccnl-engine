"""Noleggio autobus ANAV art. 46 c. 2: the hourly divisor follows the week.

191 for custodians and night guards (44 hours, art. 26), 182 for car
drivers (42 hours), 173 for the 40-hour week.  Level A1, January 2026:
monthly elements of the hourly base / divisor.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

pytestmark = pytest.mark.census("noleggio-autobus-conducente-anav")


def _divisor(week: int | None) -> tuple[Decimal, Decimal]:
    hours = None if week is None else WeeklyHours(Decimal(week))
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 27),
            employment=Employment(
                ccnl_id="noleggio-autobus-conducente-anav",
                level_code="A1",
                contract_type=Permanent(),
                seniority=new_hire(2026),
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
                pension_fund=NoPensionFund(),
                weekly_hours=hours,
                full_time_weekly_hours=hours,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(OvertimeEvent(date(2026, 1, 14), Decimal(1)),)),
        )
    )
    (decision,) = (
        d for d in result.decisions if "hourly_divisor" in d.inputs and d.amount
    )
    monthly = Decimal(str(decision.inputs["hourly_base_monthly"]))
    return Decimal(str(decision.inputs["hourly_divisor"])), monthly


@pytest.mark.parametrize(
    ("week", "divisor"), [(44, "191"), (42, "182"), (40, "173"), (None, "173")]
)
def test_the_divisor_of_the_week(week: int | None, divisor: str) -> None:
    """Custodians 191, car drivers 182, the rest 173."""
    assert _divisor(week)[0] == Decimal(divisor)
