"""Full payroll runs for the Federmeccanica text cases, level C3."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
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
from ccnl_engine.balance.models import PeriodState
from ccnl_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WeeklyHours,
    WorkerCategory,
)

if TYPE_CHECKING:
    from ccnl_engine.events import SicknessEpisode, WorkEvent

#: The categories whose statutory pay in sickness differs.
OPERAIO = WorkerCategory.OPERAIO
IMPIEGATO = WorkerCategory.IMPIEGATO


def run(
    month: int,
    *events: WorkEvent,
    category: WorkerCategory = OPERAIO,
    hired: date = date(2024, 1, 1),
    probation_until: date | None = None,
    ended: date | None = None,
    ended_by: TerminationCause = TerminationCause.DISMISSAL,
    apprentice: Apprentice | None = None,
    fixed_term: FixedTerm | None = None,
    earlier: tuple[SicknessEpisode, ...] = (),
    week: tuple[int, int] | None = None,
    thirteenth: bool = False,
    company_premium: bool | None = None,
) -> PeriodResult:
    """Calculate a run of 2026 of a firm of 60 employees.

    ``week`` is the weekly hours of the worker and of the full time.

    Returns:
        The payroll result with the events, after the ``earlier`` sickness
        episodes.
    """
    zero = PeriodState.zero()
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.thirteenth(2026, month)
            if thirteenth
            else PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="metalmeccanico-federmeccanica",
                level_code="C3",
                contract_type=apprentice or fixed_term or Permanent(),
                category=category,
                employment_period=EmploymentPeriod(
                    hired,
                    ended,
                    ended_by if ended else None,
                    just_cause=False if ended else None,
                    probation_until=probation_until,
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(Decimal(week[0])) if week else None,
                full_time_weekly_hours=WeeklyHours(Decimal(week[1])) if week else None,
            ),
            employer=EmployerProfile(
                headcount=Headcount(60), second_level_premium=company_premium
            ),
            facts=PeriodFacts(events=events),
            opening_state=replace(
                zero, accrual=replace(zero.accrual, sickness_episodes=earlier)
            ),
        )
    )


def paid(result: PeriodResult, suffix: str) -> Decimal:
    """Return the amount of the items whose id ends in ``suffix``.

    Returns:
        Their sum, zero without one.
    """
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith(suffix)), Decimal(0)
    )
