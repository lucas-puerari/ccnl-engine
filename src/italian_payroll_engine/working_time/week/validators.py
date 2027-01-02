"""The notice of an hour priced without the full-time week of the worker.

A CCNL may set several normal weeks for the staff of one level, each with its
own hourly divisor: FISM arts. 51 and 56, 32 hours for the teachers of the
scuola dell'infanzia, 35 for the educators, 37 for the others.  The level does
not tell which is the worker's; not stated, the hour is the one of the CCNL
divisor, too low for a shorter week.  Only the weeks whose ``usual_levels``
name the level raise the notice: a week of a few workers (Commercio art. 215,
the custodians on 42 or 45 hours) says nothing on every other run.

A CCNL with a ``default_week`` gives every worker one: the notice then says
which hours the run took.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.run.types import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["unstated_week_issue"]

_SUPPLEMENTS = (HolidayWorkEvent, NightShiftEvent, ShiftWorkEvent)
_MONTHLY = frozenset({RunKind.REGULAR, RunKind.TERMINATION})


def _takes_hour(event: WorkEvent) -> bool:
    """Return whether the CCNL hour prices ``event``.

    Returns:
        ``False`` when the caller states the hourly rate or the amount.
    """
    if isinstance(event, OvertimeEvent):
        return event.hourly_rate is None
    return isinstance(event, _SUPPLEMENTS) and event.supplement_amount is None


def _default_week_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a month on the full-time week of the CCNL.

    Returns:
        A provisional notice that does not block the payment, naming the hours
        and, when not stated, the hire day they depend on; ``None`` for an extra
        month, which reads no hours.
    """
    request = ctx.request
    week = request.full_time_weekly_hours
    if week is None or ctx.payment.run_id.kind not in _MONTHLY:
        return None
    hire = (
        ""
        if request.employment_period is not None
        else ", read without the day of the hire (Employment.employment_period)"
    )
    return CalculationIssue(
        code="full_time_week_default",
        capability="working_hours",
        message=(
            f"the employment states no weekly hours: the run takes {week.value} "
            f"hours, the week of the CCNL for the hire and the firm{hire}; "
            "the hourly divisor and the permits follow it; state "
            "Employment.full_time_weekly_hours"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="full_time_weekly_hours",
        blocks=False,
    )


def unstated_week_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of an hour priced on a week the caller did not state.

    Returns:
        A provisional notice that does not block the payment, naming
        ``full_time_weekly_hours`` and the weeks; ``None`` with a stated
        week, without an hour to price, or for a level that no week names; the
        notice of the week of the CCNL when the run took it.
    """
    if ctx.defaulted_week:
        return _default_week_issue(ctx)
    request, ccnl = ctx.request, ctx.contract.ccnl
    if request.full_time_weekly_hours is not None:
        return None
    rules = ccnl.work_rules
    supplements = None if rules is None else rules.time_supplements
    if supplements is None or not any(_takes_hour(e) for e in request.events):
        return None
    weeks = sorted(
        w.weekly_hours
        for w in supplements.week_divisors
        if request.level_code in w.usual_levels
    )
    if not weeks:
        return None
    named = ", ".join(str(w) for w in weeks)
    return CalculationIssue(
        code="full_time_week_default",
        capability="overtime",
        message=(
            f"the CCNL sets a normal week of {named} hours for some staff of "
            f"level {request.level_code}, with an hour of its own, and the "
            "employment states none: the hour shown is the one of the "
            "general divisor of the CCNL; state Employment.full_time_weekly_hours"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="full_time_weekly_hours",
        blocks=False,
    )
