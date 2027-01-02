"""Handler of a paid study permit: its hours against the CCNL allowance.

Hours within the allowance keep the month whole.  Hours past it are not
owed as paid permit, and what they are instead (ferie, ROL, an unpaid
absence) is a choice of the worker and the employer: the event is refused.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.leave.handlers import LEAVE, PAID_IN_MONTHLY_PAY
from italian_payroll_engine.leave.study.days.handlers import day_permit
from italian_payroll_engine.leave.study.models import StudyPermitKind

if TYPE_CHECKING:
    from italian_payroll_engine.leave.study.inputs import StudyPermitEvent
    from italian_payroll_engine.leave.study.models import StudyPermitAllowance

__all__ = ["_handle_study_permit"]

_PATH = "work_rules.study_permits"


def _allowance(event: StudyPermitEvent, ctx: _EventHandlerCtx) -> StudyPermitAllowance:
    """Return the CCNL allowance of the permit.

    Returns:
        The allowance of the event's kind.

    Raises:
        InvalidInputError: When the CCNL file holds none.
    """
    ccnl = ctx.hourly.ccnl
    work = None if ccnl is None else ccnl.work_rules
    permits = None if work is None else work.study_permits
    allowance = None if permits is None else permits.of(event.kind)
    if allowance is None:
        msg = (
            f"StudyPermitEvent: the CCNL ({ctx.hourly.ruleset}) has no "
            f"{event.kind} allowance in the engine"
        )
        raise InvalidInputError(msg, field="StudyPermitEvent.kind", feature=LEAVE)
    if allowance.required_role is not None and allowance.required_role not in (
        ctx.hourly.roles or ()
    ):
        msg = (
            f"StudyPermitEvent: {event.kind} requires "
            f"the {allowance.required_role} role"
        )
        raise InvalidInputError(msg, field="StudyPermitEvent.kind", feature=LEAVE)
    return allowance


def _handle_study_permit(event: StudyPermitEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Check the hours of the permit: no pay of their own, none deducted.

    Returns:
        Handler result with the ``leave`` decision only.

    Raises:
        InvalidInputError: When the hours, with those taken before, are more
            than the CCNL grants the worker.
    """
    allowance = _allowance(event, ctx)
    if event.kind is StudyPermitKind.EXAM_SELECTION:
        return day_permit(event, allowance, ctx)
    leave = ctx.leave
    ratio = None if leave is None else leave.part_time_ratio
    vertical = leave is not None and leave.vertical
    granted = allowance.hours_for(ratio, vertical=vertical)
    source = allowance.provenance.location
    path = f"{_PATH}.{event.kind}"
    term = allowance.fixed_term_bank
    if term is not None and ctx.fixed_term_leave is not None:
        granted = term.limit(granted, ctx.fixed_term_leave, event.event_date)
        source = term.provenance.location
        path += ".fixed_term_bank"
    left = max(
        granted
        - (
            Decimal(0)
            if allowance.per_event_hours is not None
            else event.hours_taken_before
        ),
        Decimal(0),
    )
    if allowance.per_event_hours is not None and event.hours_taken_before:
        msg = "per-exam permits do not take a prior annual hours total"
        raise InvalidInputError(
            msg,
            field="StudyPermitEvent.hours_taken_before",
            feature=LEAVE,
        )
    if event.hours > left:
        msg = (
            f"StudyPermitEvent of {event.event_date}: {event.hours} hours of "
            f"{event.kind} against {left:f} left of the {granted:f} the CCNL pays the "
            f"worker in {allowance.years} year(s)"
        )
        raise InvalidInputError(
            msg,
            field="StudyPermitEvent.hours",
            feature=LEAVE,
            remediation=(
                "State the hours past the allowance as a LeaveTakenEvent or an "
                "AbsenceEvent."
            ),
        )
    decision = CalculationDecision(
        capability=LEAVE,
        status=CalculationStatus.FINAL,
        reason_code=PAID_IN_MONTHLY_PAY,
        rule=ctx.hourly.rule_of(path),
        rule_version=ctx.hourly.version,
        inputs={
            "kind": str(event.kind),
            "hours": event.hours,
            "hours_taken_before": event.hours_taken_before,
            "hours_granted": granted,
            "years": Decimal(allowance.years),
        },
        source=source,
        amount=Decimal(0),
    )
    return EventEffect(decisions=[decision])
