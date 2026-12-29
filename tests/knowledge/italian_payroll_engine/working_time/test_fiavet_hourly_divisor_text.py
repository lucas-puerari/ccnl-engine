"""FIAVET art. 146 (signed 2019 text, p. 56): the hourly divisor.

"La retribuzione oraria si ottiene dividendo la retribuzione per: - 192 per il
personale con orario normale di quarantacinque ore settimanali; - 172 per il
personale con orario normale di quaranta ore settimanali."

Level 4, March 2026, minimum 1640.69, two weekday overtime hours at 30%:
1640.69 / 172 x 1.30 x 2 = 24.80 on a 40-hour week; / 192 = 22.22 on the
45-hour week of the discontinuous staff (art. 106 c. 4).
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
    PeriodInput,
)
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.period.inputs import PeriodFacts

pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")

_HIRED = date(2025, 1, 1)


@pytest.mark.parametrize(
    ("week", "divisor", "amount"),
    [(40, "172", "24.80"), (45, "192", "22.22")],
    ids=["forty-hours-172", "forty-five-hours-192"],
)
def test_the_divisor_follows_the_normal_week(
    week: int, divisor: str, amount: str
) -> None:
    """172 on a 40-hour week, 192 on a 45-hour week."""
    hours = WeeklyHours(Decimal(week))
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="agenzie-viaggio-fiavet",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                weekly_hours=hours,
                full_time_weekly_hours=hours,
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=(OvertimeEvent(date(2026, 3, 10), Decimal(2)),)),
        )
    )
    (band,) = [
        d for d in result.decisions if d.reason_code == "ccnl_overtime_band_applied"
    ]
    (rate,) = [
        d for d in result.decisions if d.reason_code == "ccnl_hourly_rate_derived"
    ]
    assert rate.inputs["hourly_divisor"] == Decimal(divisor)
    assert band.amount == Decimal(amount)
