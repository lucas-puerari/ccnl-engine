"""Runs of 2026 of a worker of Portieri Confedilizia, hired in 2020."""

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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    PeriodState,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.inputs import DismissalGround

__all__ = ["HIRED", "ended", "item", "month"]

_CCNL = "portieri-fabbricati-confedilizia"
HIRED = date(2020, 1, 1)
#: Porters with lodging, paid the on-call duty unless stated as none.
_HOUSED = frozenset({"A2", "A4", "A7", "A9"})


def month(
    level: str,
    number: int,
    *events: WorkEvent,
    patron: str | None = "12-07",
    carries: bool | None = None,
    as_permit: tuple[str, ...] = (),
    opening: PeriodState | None = None,
    run: PayrollRun | None = None,
    facts: PeriodFacts | None = None,
    **worker: object,
) -> PeriodResult:
    """Return the regular run of a month of 2026, or another ``run`` in it.

    Returns:
        The result for a permanent worker with two scatti, hired in 2020; no
        task on the building unless ``worker`` states one.
    """
    period = worker.get("employment_period", EmploymentPeriod(HIRED))
    assert isinstance(period, EmploymentPeriod)
    base = Employment(
        ccnl_id=_CCNL,
        level_code=level,
        contract_type=Permanent(),
        employment_period=period,
        seniority=SeniorityFact.since(
            period.started_on, SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
        roles=frozenset(),
        assigned_tasks={"on_call": Decimal(0)} if level in _HOUSED else {},
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(2026, number),
            payment_date=date(2026, number, 27),
            employment=replace(base, **worker),  # type: ignore[arg-type]
            employer=EmployerProfile(
                headcount=Headcount(1),
                patron_saint_day=patron,
                permit_carryover=carries,
            ),
            facts=facts or PeriodFacts(events=events, holidays_as_permit=as_permit),
            opening_state=opening or PeriodState.zero(),
        )
    )


def ended(
    on: date,
    cause: TerminationCause = TerminationCause.DISMISSAL,
    ground: DismissalGround | None = None,
    hired: date = HIRED,
) -> EmploymentPeriod:
    """Return an employment that ends ``on`` a day, without a just cause.

    Returns:
        From ``hired``, by default 1 January 2020.
    """
    return EmploymentPeriod(hired, on, cause, False, dismissal_ground=ground)


def item(result: PeriodResult, prefix: str) -> Decimal | None:
    """Return the sum of the pay items whose id starts with ``prefix``.

    Returns:
        ``None`` without one.
    """
    found = [i.amount for i in result.pay_items if i.item_id.startswith(prefix)]
    return sum(found, Decimal(0)) if found else None
