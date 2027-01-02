"""Handler of a week of a programme of flexibility: a decision, no pay."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.leave.flexibility.rules import schedule_decision

if TYPE_CHECKING:
    from italian_payroll_engine.leave.flexibility.inputs import FlexibilityWeekEvent
    from italian_payroll_engine.leave.flexibility.models import FlexibilityPermits

__all__ = ["PROGRAMME_UNSTATED", "_handle_flexibility_week"]

#: Notice of a week whose permit depends on a programme not stated.
PROGRAMME_UNSTATED = "flexibility_programme_unstated"
_LEAVE = "leave"


def _check_programme(
    event: FlexibilityWeekEvent, flex: FlexibilityPermits | None
) -> None:
    """Refuse a programme the CCNL does not have, or below the week.

    Raises:
        InvalidInputError: When the CCNL sets no permit by programme, no
            programme has the hours and the weeks stated, or the week is over
            its limit.
    """
    hours, weeks = event.programme_hours, event.programme_weeks
    if hours is None and weeks is None:
        return
    worked = event.hours_worked
    bands = flex.bands if flex is not None and flex.by_programme else ()
    known = [b for b in bands if b.of_programme(Decimal(0), hours, weeks)]
    if any(b.of_programme(worked, hours, weeks) for b in known):
        return
    field, stated = (
        ("programme_weeks", str(weeks))
        if hours is None
        else ("programme_hours", str(hours))
    )
    limits = ", ".join(
        f"{b.up_to_hours} hours"
        + ("" if b.programme_weeks is None else f" for {b.programme_weeks} weeks")
        for b in bands
    )
    reason = (
        "the CCNL sets no permit by the programme of flexibility"
        if not bands
        else f"the week has {worked} hours, over its programme"
        if known
        else f"the programmes of the CCNL reach {limits}"
    )
    msg = f"FlexibilityWeekEvent.{field} {stated}: {reason}"
    raise InvalidInputError(msg, field=f"FlexibilityWeekEvent.{field}", feature=_LEAVE)


def _programme_notice(
    event: FlexibilityWeekEvent, flex: FlexibilityPermits
) -> CalculationIssue:
    hours, weeks = event.programme_hours, event.programme_weeks
    found = flex.candidates(event.hours_worked, hours, weeks)
    asked = [
        f"FlexibilityWeekEvent.{name}"
        for name, open_ in (
            ("programme_hours", len({b.up_to_hours for b in found}) > 1),
            ("programme_weeks", len({b.programme_weeks for b in found}) > 1),
        )
        if open_
    ]
    return CalculationIssue(
        code=PROGRAMME_UNSTATED,
        capability=_LEAVE,
        message=(
            f"the week of {event.event_date} is credited {found[0].minutes} minutes "
            "of permit, the least of the programmes of flexibility it can be of; "
            f"another owes {max(b.minutes for b in found)}: state {' and '.join(asked)}"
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
    schedule_inputs, duration_issues = schedule_decision(event, flex)
    _check_programme(event, flex)
    stated = event.hours_worked, event.programme_hours, event.programme_weeks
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
            "permit_hours": Decimal(0) if flex is None else flex.hours_for(*stated),
            **schedule_inputs,
        },
        source=None if flex is None else flex.provenance.location,
        amount=Decimal(0),
    )
    issues = (
        [_programme_notice(event, flex)]
        if flex is not None and flex.needs_programme(*stated)
        else []
    )
    return EventEffect(decisions=[decision], issues=[*issues, *duration_issues])
