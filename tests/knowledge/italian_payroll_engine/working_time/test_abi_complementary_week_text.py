"""Art. 3(2), signed coordinated PDF pp. 11-12, CNEL 221747.

A complementary worker hired after 19 January 2012 works 39 hours and
30 minutes weekly from 1 July 2024. The table for a new hire is 80%.
The separate 2.5-hour annual reduction for reassigned staff is not tested
here and remains open in the census.
"""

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


def test_a_complementary_full_time_week_is_not_prorated() -> None:
    """39.5 hours keep EUR 2,193.87, then one extra weekday hour adds EUR 13.38.

    At 3A1, the 2026 table is EUR 2,742.34. Its 80% complementary
    table is EUR 2,193.87; 2,193.87 / 204.92 * 1.25 is EUR 13.38.
    The hourly divisor is the signed art. 114 divisor, not 39.5 * 52 / 12.
    """
    hired = date(2025, 1, 1)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 20),
            employment=Employment(
                ccnl_id="bancari-abi",
                level_code="3A1",
                contract_type=Permanent(entry_pay=True),
                roles=frozenset({"complementary_activity"}),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                weekly_hours=WeeklyHours(Decimal("39.5")),
                full_time_weekly_hours=WeeklyHours(Decimal("39.5")),
                pension_fund=NoPensionFund(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(
                events=(
                    OvertimeEvent(
                        date(2026, 3, 10),
                        Decimal(1),
                        kind=OvertimeKind.WEEKDAY,
                        weekly_hours_before=Decimal("39.5"),
                    ),
                )
            ),
        )
    )
    assert result.period_gross == Decimal("2207.25")
