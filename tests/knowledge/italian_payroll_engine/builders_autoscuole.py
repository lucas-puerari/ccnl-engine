"""Chained runs of a worker of level 4 of Autoscuole, hired in May 2026."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

if TYPE_CHECKING:
    from italian_payroll_engine import PayrollRun
    from italian_payroll_engine.events import (
        LeaveTakenEvent,
        SicknessEpisode,
        WorkInjuryEvent,
    )
    from italian_payroll_engine.period.results import PeriodResult

HIRED = date(2026, 5, 1)


def autoscuole_run(
    run: PayrollRun,
    state: PeriodState | None,
    *events: LeaveTakenEvent | SicknessEpisode | WorkInjuryEvent,
    hired: date = HIRED,
    ended: date | None = None,
    last_of_year: bool = False,
) -> PeriodResult:
    """Return the result of ``run`` on ``state`` with ``events``.

    Returns:
        The period result, paid on the 27th.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 27),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, ended),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=events),
            opening_state=state or PeriodState.zero(),
            planned_payments=() if last_of_year else None,
        )
    )
