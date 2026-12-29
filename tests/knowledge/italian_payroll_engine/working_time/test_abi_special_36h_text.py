"""Art. 108(5-6), coordinated PDF p. 255: the special 36-hour week."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

pytestmark = pytest.mark.census("bancari-abi")


def test_special_week_still_pays_the_full_stipendio_and_a_weekday_extra_hour() -> None:
    """A 4 x 9 worker has 36 scheduled hours at EUR 2,742.34/month.

    One extra weekday hour pays 2,742.34 / 204.92 x 1.25 = EUR 16.73.
    Art. 108(6) gives no additional allowance solely for this schedule.
    """
    hired = date(2025, 1, 1)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 20),
            employment=Employment(
                ccnl_id="bancari-abi",
                level_code="3A1",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                weekly_hours=WeeklyHours(Decimal(36)),
                full_time_weekly_hours=WeeklyHours(Decimal(36)),
                pension_fund=NoPensionFund(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(
                events=(
                    OvertimeEvent(
                        date(2026, 3, 10),
                        Decimal(1),
                        kind=OvertimeKind.WEEKDAY,
                        weekly_hours_before=Decimal(36),
                    ),
                )
            ),
        )
    )
    assert result.period_gross == Decimal("2759.07")
