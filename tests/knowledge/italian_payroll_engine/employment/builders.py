"""Runs of 2026 of a worker hired in January 2018 or 2020, by category."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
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
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

__all__ = [
    "amounts",
    "commercio_run",
    "dismissed",
    "gross_before_public_tfr",
    "march_run",
    "notice_paid",
]

_HIRED = date(2018, 1, 1)
_END = date(2026, 3, 31)
_COMMERCIO_HIRED = date(2020, 1, 1)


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


def commercio_run(
    *events: WorkEvent,
    month: int = 3,
    run: PayrollRun | None = None,
    employer: EmployerProfile | None = None,
    facts: PeriodFacts | None = None,
    **worker: object,
) -> PeriodResult:
    """Return a run of 2026 of a Commercio worker, level IV and hired in 2020.

    ``worker`` replaces fields of the ``Employment``; without a seniority of
    its own the service counts from the hire of its ``employment_period``.
    An ``opening`` in it is the closing state of the run before.
    ``facts`` states the other facts of the month beside the events.
    A ``payment_date`` in ``worker`` replaces the 27th of ``month``.

    Returns:
        The result of the run, the regular one of ``month`` by default.
    """
    base = Employment(
        ccnl_id="commercio-confcommercio",
        level_code="4",
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(_COMMERCIO_HIRED, None),
        seniority=SeniorityFact.since(
            _COMMERCIO_HIRED, SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
        roles=frozenset(),
    )
    opening = worker.pop("opening", None)
    paid_on = worker.pop("payment_date", None)
    period = worker.get("employment_period")
    if isinstance(period, EmploymentPeriod):
        worker.setdefault(
            "seniority",
            SeniorityFact.since(period.started_on, SenioritySource.EMPLOYER_RECORDS),
        )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(2026, month),
            payment_date=paid_on
            if isinstance(paid_on, date)
            else date(2026, month, 27),
            employment=replace(base, **worker),  # type: ignore[arg-type]
            employer=employer or EmployerProfile(headcount=Headcount(20)),
            facts=replace(facts or PeriodFacts(), events=events),
            opening_state=opening
            if isinstance(opening, PeriodState)
            else PeriodState.zero(),
        )
    )


def gross_before_public_tfr(result: PeriodResult, *, paid: bool = False) -> Decimal:
    """Compare a run with the agreement's unreduced pay figures.

    Returns:
        The period gross, or the paid gross if requested, before the reduction.
    """
    gross = result.paid_gross if paid else result.period_gross
    return gross - sum(
        (
            item.amount
            for item in result.pay_items
            if item.kind == "public_tfr_reduction"
        ),
        Decimal(0),
    )


def amounts(result: PeriodResult, prefix: str) -> list[Decimal]:
    """Return the amounts of the pay items whose id starts with ``prefix``.

    Returns:
        The amounts in the order of the result.
    """
    return [i.amount for i in result.pay_items if i.item_id.startswith(prefix)]
