"""Ordinary hours of the months a new hire waited (Prevedi, operai).

The fourth month pays the contribution of the first three, and a shorter
employment ends with a sum, both on the ordinary hours of each earlier month.
The caller states them in ``PeriodFacts.earlier_ordinary_hours``; otherwise
they are the ones of the runs the engine closed, kept in the state while the
contribution waits (:func:`waiting_months`).  A month the state does not hold,
or closed without its hours, leaves them unknown: never a sum of some months.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

from ccnl_engine.balance.competence.month.models import ClosedMonth
from ccnl_engine.fund.contractual.deferral.rules import new_hire
from ccnl_engine.fund.contractual.models import EARLIER_HOURS_UNKNOWN
from ccnl_engine.run.models import RunKind
from ccnl_engine.types import present

if TYPE_CHECKING:
    from decimal import Decimal

    from ccnl_engine.decision.models import CalculationIssue
    from ccnl_engine.period.context.services import RunContext

__all__ = ["earlier_hours", "waiting_months"]


def _months_before(ctx: RunContext) -> tuple[date, ...]:
    """Return the months of the employment before the one of the run.

    Returns:
        Their first days, oldest first.
    """
    period, now = present(ctx.request.employment_period), ctx.request.period_id
    first = period.started_on.year * 12 + period.started_on.month - 1
    return tuple(
        date(index // 12, index % 12 + 1, 1)
        for index in range(first, now.year * 12 + now.month - 1)
    )


def earlier_hours(ctx: RunContext) -> tuple[Decimal, ...] | CalculationIssue:
    """Return the ordinary hours of each month before the one of the run.

    Returns:
        The hours the caller states, else those of the closed runs; the issue
        that names the unknown months when one is missing.
    """
    stated = ctx.request.earlier_ordinary_hours
    if stated is not None:
        return stated
    closed = {m.month: m.ordinary_hours for m in ctx.opening.accrual.closed_months}
    hours = {month: closed.get(month) for month in _months_before(ctx)}
    unknown = ", ".join(f"{m:%Y-%m}" for m, value in hours.items() if value is None)
    if unknown:
        return replace(
            EARLIER_HOURS_UNKNOWN,
            message=f"{EARLIER_HOURS_UNKNOWN.message} (unknown: {unknown})",
        )
    return tuple(value for value in hours.values() if value is not None)


def waiting_months(ctx: RunContext) -> tuple[ClosedMonth, ...]:
    """Return the closed months the state keeps after the run.

    Returns:
        Those of the opening state and the month of a regular run, while the
        contribution of an hourly category waits; empty for any other worker
        and once the wait is over.
    """
    spec = ctx.contract.ccnl.parameters.contractual_fund_contribution
    hire = new_hire(ctx)
    if (
        spec is None
        or hire is None
        or not hire.waiting
        or ctx.worker_category not in (spec.hourly_categories or ())
    ):
        return ()
    kept = ctx.opening.accrual.closed_months
    if ctx.run_kind is not RunKind.REGULAR:
        return kept
    now, own = ctx.request.period_id, ctx.request.ordinary_hours_worked
    month = ClosedMonth(
        date(now.year, now.month, 1), None if own is None else own.value
    )
    return (*kept, month)
