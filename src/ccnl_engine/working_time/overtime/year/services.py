"""The hours of the year the closing state keeps, and the decision on them."""

from __future__ import annotations

from dataclasses import fields, replace
from datetime import date
from typing import TYPE_CHECKING

from ccnl_engine.balance.competence.month.models import ClosedMonth, ExtraHours
from ccnl_engine.decision.models import CalculationDecision, CalculationStatus
from ccnl_engine.event.facade import OvertimeEvent
from ccnl_engine.run.models import RunKind
from ccnl_engine.working_time.overtime.year.rules import (
    closed_hours,
    counts_the_year,
    event_hours,
)

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["extra_hour_months", "year_hours_decisions"]

#: Reason of the hours of the year read from the closed months.
COUNTED_CODE = "year_hours_from_closed_months"


def _sum(one: ExtraHours, two: ExtraHours) -> ExtraHours:
    return ExtraHours(**{
        f.name: getattr(one, f.name) + getattr(two, f.name) for f in fields(ExtraHours)
    })


def extra_hour_months(ctx: RunContext) -> tuple[ClosedMonth, ...]:
    """Return the closed months of the year with their hours after the run.

    Returns:
        Those of the opening state and the month of a regular run; the hours
        another run pays join its month, when that is kept; empty where no
        rule of the CCNL counts the hours of the year.
    """
    if not counts_the_year(ctx.contract.ccnl):
        return ()
    now = ctx.request.period_id
    first, own = date(now.year, now.month, 1), event_hours(ctx.request.events, now.year)
    kept = tuple(
        ClosedMonth(m.month, extra_hours=m.extra_hours)
        for m in ctx.opening.accrual.closed_months
        if m.month.year == now.year and m.extra_hours is not None
    )
    if ctx.run_kind is RunKind.REGULAR:
        return (*kept, ClosedMonth(first, extra_hours=own))
    return tuple(
        replace(m, extra_hours=_sum(m.extra_hours, own))
        if m.month == first and m.extra_hours is not None
        else m
        for m in kept
    )


def year_hours_decisions(ctx: RunContext) -> tuple[CalculationDecision, ...]:
    """Return the decision on the hours of the year before the run.

    Returns:
        One with the hours of the closed months, for a run with overtime or
        extra hours; none in the first month or when a month is unknown.
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    kept = [
        m.month
        for m in request.opening_state.accrual.closed_months
        if m.month.year == request.period_id.year and m.extra_hours is not None
    ]
    closed = closed_hours(request)
    if (
        not counts_the_year(ccnl)
        or not kept
        or closed is None
        or not any(isinstance(e, OvertimeEvent) for e in request.events)
    ):
        return ()
    return (
        CalculationDecision(
            capability="overtime",
            status=CalculationStatus.FINAL,
            reason_code=COUNTED_CODE,
            rule=f"{ccnl.meta.ccnl_id}:work_rules.time_supplements",
            rule_version=str(ctx.contract.tctx.competence.year),
            inputs={
                "first_month": f"{kept[0]:%Y-%m}",
                "last_month": f"{kept[-1]:%Y-%m}",
                **{f.name: getattr(closed, f.name) for f in fields(ExtraHours)},
            },
        ),
    )
