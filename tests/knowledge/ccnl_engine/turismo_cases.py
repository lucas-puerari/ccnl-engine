"""Full payroll runs for the Turismo Federalberghi text cases."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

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
    TerminationCause,
    Weekday,
)

if TYPE_CHECKING:
    from ccnl_engine.events import WorkEvent


def run(
    kind: str,
    month: int,
    *,
    hired: date = date(2025, 1, 1),
    events: tuple[WorkEvent, ...] = (),
    ended: date | None = None,
    weekly_rest_day: Weekday = Weekday.SUNDAY,
) -> PeriodResult:
    """Calculate an actual level-four, full-time 2026 payroll run.

    Returns:
        The payroll result for the specified period and events.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=getattr(PayrollRun, kind)(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired,
                    ended,
                    TerminationCause.DISMISSAL if ended else None,
                    just_cause=False if ended else None,
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_rest_day=weekly_rest_day,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )
