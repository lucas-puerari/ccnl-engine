"""Handler of a week of a programme of flexibility: a decision, no pay."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.event.handlers import EventEffect, _EventHandlerCtx

if TYPE_CHECKING:
    from ccnl_engine.leave.flexibility.inputs import FlexibilityWeekEvent
    from ccnl_engine.leave.flexibility.models import FlexibilityPermits

__all__ = ["PROGRAMME_UNSTATED", "_handle_flexibility_week"]

#: Notice of a week whose permit depends on a programme not stated.
PROGRAMME_UNSTATED = "flexibility_programme_unstated"
_LEAVE = "leave"


def _check_programme(
    event: FlexibilityWeekEvent, flex: FlexibilityPermits | None
) -> None:
    """Refuse a programme the CCNL does not have, or below the week.

    Raises:
        InvalidInputError: When the CCNL sets no permit by programme, the
            limit is not one of its programmes, or the week is over it.
    """
    stated = event.programme_hours
    if stated is None:
        return
    limits = (
        [b.up_to_hours for b in flex.bands]
        if flex is not None and flex.by_programme
        else []
    )
    if stated in limits and event.hours_worked <= stated:
        return
    reason = (
        "the CCNL sets no permit by the programme of flexibility"
        if not limits
        else f"the programmes of the CCNL reach {', '.join(map(str, limits))} hours"
        if stated not in limits
        else f"the week has {event.hours_worked} hours, over its programme"
    )
    msg = f"FlexibilityWeekEvent.programme_hours {stated}: {reason}"
    raise InvalidInputError(
        msg, field="FlexibilityWeekEvent.programme_hours", feature=_LEAVE
    )


def _programme_notice(
    event: FlexibilityWeekEvent, flex: FlexibilityPermits
) -> CalculationIssue:
    return CalculationIssue(
        code=PROGRAMME_UNSTATED,
        capability=_LEAVE,
        message=(
            f"the week of {event.event_date} is credited the permit of a programme "
            f"up to {flex.bands[0].up_to_hours} hours; a programme of a higher limit "
            "owes more: state FlexibilityWeekEvent.programme_hours"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )


def _handle_flexibility_week(
    event: FlexibilityWeekEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Decide the week: the month pays it as normal, the permit is credited.

    Returns:
        Handler result with the ``leave`` decision only: final when the CCNL
        sets permits for a flexible week, incomplete otherwise; with a
        notice when the permit depends on a programme not stated.
    """
    terms = ctx.leave
    rules = None if terms is None else terms.rules
    flex = None if rules is None else rules.flexibility
    _check_programme(event, flex)
    decision = CalculationDecision(
        capability="leave",
        status=CalculationStatus.INCOMPLETE
        if flex is None
        else CalculationStatus.FINAL,
        reason_code="flexibility_not_modelled" if flex is None else "flexibility_week",
        rule=(
            "work_rules.leave_rules.flexibility"
            if terms is None
            else f"{terms.ruleset}:work_rules.leave_rules.flexibility"
        ),
        rule_version="unknown" if terms is None else terms.version,
        inputs={
            "hours_worked": event.hours_worked,
            "permit_hours": Decimal(0)
            if flex is None
            else flex.hours_for(event.hours_worked, event.programme_hours),
        },
        source=None if flex is None else flex.provenance.location,
        amount=Decimal(0),
    )
    unstated = (
        flex is not None
        and event.programme_hours is None
        and flex.needs_programme(event.hours_worked)
    )
    issues = [_programme_notice(event, flex)] if flex is not None and unstated else []
    return EventEffect(decisions=[decision], issues=issues)
