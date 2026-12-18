"""Full payroll runs for the Pubblici Esercizi FIPE text cases."""

from __future__ import annotations

from datetime import date

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    Weekday,
)

_HIRED = date(2025, 1, 1)


def run(month: int, *, weekly_rest_day: Weekday = Weekday.SUNDAY) -> PeriodResult:
    """Calculate a level-4, full-time 2026 regular run of a worker hired in 2025.

    Returns:
        The payroll result of the month.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
                weekly_rest_day=weekly_rest_day,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
