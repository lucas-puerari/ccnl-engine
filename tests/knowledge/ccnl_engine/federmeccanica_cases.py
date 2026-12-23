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
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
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
    earlier: tuple[SicknessEpisode, ...] = (),
) -> PeriodResult:
    """Calculate a regular run of 2026, full time, a firm of 60 employees.

    Returns:
        The payroll result with the events, after the ``earlier`` sickness
        episodes.
    """
    zero = PeriodState.zero()
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="metalmeccanico-federmeccanica",
                level_code="C3",
                contract_type=apprentice or Permanent(),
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
            ),
            employer=EmployerProfile(headcount=Headcount(60)),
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
