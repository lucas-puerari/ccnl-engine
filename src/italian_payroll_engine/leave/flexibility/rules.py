"""Select and validate the ordinary week of a planned flexible schedule."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING, Never

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.leave.flexibility.inputs import FlexibilityWeekEvent
    from italian_payroll_engine.leave.flexibility.models import (
        FlexibilityPermits,
        FlexibilitySchedule,
    )
    from italian_payroll_engine.leave.models import LeaveRules


def with_grade_week(
    rules: LeaveRules, work: CCNLWorkRules, grade: str, day: date
) -> LeaveRules:
    """Use the contractual normal week of the effective grade.

    Returns:
        The leave rules with the grade-specific schedule, or the original rules
        when there is no such schedule or no separate normal week is stated.
    """
    flex, time = rules.flexibility, work.time_supplements
    if (
        flex is None
        or flex.schedule is None
        or time is None
        or time.normal_week is None
    ):
        return rules
    hours = time.normal_week.hours_at(grade, day) or flex.normal_weekly_hours
    return rules.model_copy(
        update={"flexibility": flex.model_copy(update={"normal_weekly_hours": hours})}
    )


def _reject(field: str, reason: str) -> Never:
    """Reject the invalid schedule fact.

    Raises:
        InvalidInputError: With the field and the violated contractual limit.
    """
    path = f"FlexibilityWeekEvent.{field}"
    msg = f"{path}: {reason}"
    raise InvalidInputError(msg, field=path, feature="leave")


def _validate_schedule(
    event: FlexibilityWeekEvent, flex: FlexibilityPermits, schedule: FlexibilitySchedule
) -> None:
    """Check both the scheduled week's hours and the declared high period."""
    low, high = schedule.minimum_weekly_hours, flex.bands[-1].up_to_hours
    if not low <= event.hours_worked <= high:
        _reject("hours_worked", f"schedule weeks range from {low} to {high} hours")
    limit = schedule.maximum_high_months
    if (event.programme_high_months or 0) > limit:
        _reject(
            "programme_high_months",
            f"the high periods last at most {limit} months per year",
        )
    # No calendar month exceeds 31 days; an eighteenth full week cannot fit
    # within four months. Use calendar months directly when they are stated.
    max_weeks = limit * 31 // 7
    if (event.programme_weeks or 0) > max_weeks:
        _reject(
            "programme_weeks",
            f"at most {max_weeks} full high weeks fit in {limit} months",
        )


def _duration_notice(
    event: FlexibilityWeekEvent, excess: Decimal
) -> list[CalculationIssue]:
    """Flag an above-normal week without an upper-period length.

    Returns:
        A provisional notice when the annual limit could not be checked.
    """
    if (
        not excess
        or event.programme_high_months is not None
        or event.programme_weeks is not None
    ):
        return []
    return [
        CalculationIssue(
            code="flexibility_high_duration_unstated",
            capability="leave",
            message=(
                "State FlexibilityWeekEvent.programme_high_months to check the "
                "yearly limit of the above-normal schedule"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            blocks=False,
        )
    ]


def schedule_decision(
    event: FlexibilityWeekEvent, flex: FlexibilityPermits | None
) -> tuple[dict[str, Decimal], list[CalculationIssue]]:
    """Check a grade-based schedule and identify hours exempt from premiums.

    Returns:
        Extra decision facts and any duration notice, empty outside this regime.
    """
    if flex is None or flex.schedule is None:
        return {}, []
    _validate_schedule(event, flex, flex.schedule)
    normal = flex.normal_weekly_hours
    excess = max(Decimal(0), event.hours_worked - normal)
    return {
        "normal_weekly_hours": normal,
        "planned_excess_hours": excess,
    }, _duration_notice(event, excess)
