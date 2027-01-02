"""One maternity leave passed in more than one event.

A CCNL may owe its top-up "per un periodo di cinque mesi" (Turismo art. 179
c. 1), once for the whole leave.  A part of it that begins a new event, after
the birth or by an extension of the leave, counts them from the first day of
the leave and not from its own (:attr:`.MaternityLeaveEvent.first_day_of_leave`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.inputs import MaternityLeaveEvent
    from italian_payroll_engine.absence.insured.maternity.models import MaternityRules

#: Code of the notice of a top-up a long absence after the birth takes away.
ABSENCE_ASSUMED = "maternity_absence_after_birth_assumed"
#: Code of the notice of a leave that may be the later part of another event.
FIRST_DAY_ASSUMED = "maternity_first_day_assumed"


def counted_from(event: MaternityLeaveEvent) -> date:
    """Return the first day of the whole leave ``event`` belongs to.

    Returns:
        The stated first day, or the one of the event.
    """
    return event.first_day_of_leave or event.started_on


def first_day_notice(
    event: MaternityLeaveEvent, rules: MaternityRules | None, *, topped_up: bool
) -> tuple[CalculationIssue, ...]:
    """Return the notice of a topped-up leave that may have begun before.

    Args:
        event: The leave of the run.
        rules: The maternity rules of the CCNL, ``None`` without any.
        topped_up: Whether the run pays a top-up of the leave.

    Returns:
        A provisional notice that does not block when the CCNL counts its
        top-up in months, the event is shorter than they are and does not
        state the first day of the leave; else nothing.
    """
    if rules is None or rules.integration_months is None or not topped_up:
        return ()
    end = rules.integration_end(event.started_on)
    if event.first_day_of_leave is not None or end is None or event.ended_on >= end:
        return ()
    return (
        CalculationIssue(
            code=FIRST_DAY_ASSUMED,
            capability="maternity_leave",
            message=(
                f"the CCNL tops up {rules.integration_months} months of the "
                f"leave, counted here from {event.started_on.isoformat()}: if an "
                "earlier event holds the first part of the same leave, state "
                "MaternityLeaveEvent.first_day_of_leave"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            blocks=False,
        ),
    )


def long_absence_notice(
    event: MaternityLeaveEvent, rules: MaternityRules | None, *, topped_up: bool
) -> tuple[CalculationIssue, ...]:
    """Return the notice of a top-up due only for a short absence after the birth.

    Args:
        event: The leave of the run.
        rules: The maternity rules of the CCNL, ``None`` without any.
        topped_up: Whether the run pays a top-up of the leave.

    Returns:
        A provisional notice that does not block when the CCNL limits the absence
        and the event does not say whether it is longer; else nothing.
    """
    months = None if rules is None else rules.longest_absence_after_birth
    if months is None or event.long_absence_after_birth is not None or not topped_up:
        return ()
    return (
        CalculationIssue(
            code=ABSENCE_ASSUMED,
            capability="maternity_leave",
            message=(
                f"the CCNL tops up the leave when the whole absence after the birth "
                f"lasts {months} months at most, and the run takes it as such: state "
                "MaternityLeaveEvent.long_absence_after_birth"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            blocks=False,
        ),
    )
