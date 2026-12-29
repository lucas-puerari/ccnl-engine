"""Signed rubber agreement: substitute rests and company shorter weeks."""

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
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.leave.unpaid_absence_cases import (
    accrued,
    month,
)

CCNL = "gomma-plastica-federazione-gomma-plastica"


@pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
def test_four_days_prorated_for_hire_exit_and_unpaid_suspension() -> None:
    """June has 30 days: a half-month earns 32 / 12 / 2 hours."""
    hired = month(CCNL, "I", of=6, hired=date(2026, 6, 16))
    ended = month(CCNL, "I", of=6, ended=date(2026, 6, 15))
    suspension = AbsenceEvent(
        date(2026, 6, 1),
        Decimal(80),
        end_date=date(2026, 6, 15),
        hourly_rate=Decimal(5),
        suspends_accrual=True,
    )
    suspended = month(CCNL, "I", suspension, of=6)
    for result in (hired, ended, suspended):
        assert accrued(result)["ex_festivita"] == Decimal("1.3333")


@pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
def test_firm_stated_39_hour_week_absorbs_existing_reductions() -> None:
    """One company hour weekly absorbs 52 annual hours, 32 rests plus 20 ROL."""

    def run(weekly_hours: str) -> dict[str, Decimal]:
        hired = date(2025, 1, 1)
        result = PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, 6),
                payment_date=date(2026, 6, 27),
                employment=Employment(
                    ccnl_id=CCNL,
                    level_code="I",
                    roles=frozenset(),
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(hired, None),
                    seniority=SeniorityFact.since(
                        hired, SenioritySource.EMPLOYER_RECORDS
                    ),
                    weekly_hours=WeeklyHours(Decimal(weekly_hours)),
                    full_time_weekly_hours=WeeklyHours(Decimal(weekly_hours)),
                    pension_fund=NoPensionFund(),
                    tfr_treasury_fund=False,
                ),
                employer=EmployerProfile(headcount=Headcount(20)),
                facts=PeriodFacts(),
                opening_state=PeriodState.zero(),
            )
        )
        return accrued(result)

    forty, thirty_nine = run("40"), run("39")
    assert forty["ex_festivita"] == Decimal("2.6667")
    assert thirty_nine["ex_festivita"] == Decimal("0.0000")
    assert forty["rol"] == Decimal("4.3333")
    assert thirty_nine["rol"] == Decimal("2.6667")
