"""Runs of March 2026 of a worker hired in January 2018, by category."""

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
)
from ccnl_engine.events import NoticeIndemnityEvent
from ccnl_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)

if TYPE_CHECKING:
    from decimal import Decimal

    from ccnl_engine.event.types import WorkEvent
    from ccnl_engine.period.results import PeriodResult

__all__ = ["dismissed", "march_run", "notice_paid"]

_HIRED = date(2018, 1, 1)
_END = date(2026, 3, 31)


def march_run(
    ccnl_id: str,
    level: str,
    category: WorkerCategory | None,
    *events: WorkEvent,
    roles: frozenset[str] | None = frozenset(),
    period: EmploymentPeriod | None = None,
    contract: Permanent | Apprentice | None = None,
    elements: tuple[IndividualElement, ...] = (),
) -> PeriodResult:
    """Return the regular run of March 2026, 98 months after the hire.

    Returns:
        The result of the run.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=_END,
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=category,
                roles=roles,
                contract_type=contract or Permanent(),
                employment_period=period or EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                individual_elements=elements,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def dismissed(
    ccnl_id: str,
    level: str,
    category: WorkerCategory | None,
    roles: frozenset[str] = frozenset(),
) -> PeriodResult:
    """Return the run of the worker dismissed on 31 March, no notice worked.

    Returns:
        The result of the run.
    """
    period = EmploymentPeriod(
        _HIRED, _END, ended_by=TerminationCause.DISMISSAL, just_cause=False
    )
    event = NoticeIndemnityEvent(_END)
    return march_run(ccnl_id, level, category, event, roles=roles, period=period)


def notice_paid(result: PeriodResult) -> list[Decimal]:
    """Return the notice indemnity of the run, empty when none is computed.

    Returns:
        The amounts of the first event of the run.
    """
    return [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]
