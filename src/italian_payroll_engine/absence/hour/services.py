"""The notices of an absence of hours deducted at the hourly quota."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.part_time.rules import DAY_TAKEN_AS_HORIZONTAL
from italian_payroll_engine.absence.policies import (
    resolve_absence,
    stated_rules,
    verified_rules,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = ["HOUR_WITHOUT_CLAUSE", "hour_notices"]

#: Notice of hours deducted under a CCNL whose clauses on them were not read.
HOUR_WITHOUT_CLAUSE = "absence_hour_without_clause"


def _without_clause(event: AbsenceEvent, terms: HourlyTerms) -> CalculationIssue | None:
    """Return the notice that no clause on the absences was read.

    Returns:
        The notice, ``None`` for a file with a verified absence rule or with
        the clause of its hours (``AbsenceRules.hours``).
    """
    rules = stated_rules(terms)
    verified = verified_rules(terms, event.event_date)
    if rules is None or rules.hours is not None or not isinstance(verified, str):
        return None
    divisor = resolve_absence(event, terms).divisor
    return CalculationIssue(
        code=HOUR_WITHOUT_CLAUSE,
        message=(
            f"the absence from {event.event_date} deducts each hour at the hourly "
            f"quota of the CCNL, the monthly pay over {divisor}: no clause on the "
            "absences was read, and one could set another quota; the payroll that "
            "knows it states AbsenceEvent.hourly_rate"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability="absence",
        cause=IssueCause.CONDITION,
        blocks=False,
    )


def _of_unstated_days(
    event: AbsenceEvent, terms: HourlyTerms
) -> CalculationIssue | None:
    """Return the notice on the day of a part-timer who states no pattern.

    Returns:
        The notice on hours held to the quota of a day of a horizontal part
        time; ``None`` for the others.
    """
    if not terms.part_time or terms.pattern is not None:
        return None
    if resolve_absence(event, terms).held_to is None:
        return None
    return CalculationIssue(
        code=DAY_TAKEN_AS_HORIZONTAL,
        message=(
            f"the {event.hours} hours of absence from {event.event_date} would "
            "deduct more than a day off and are held to the daily quota of a "
            "horizontal part time: no work pattern is stated, and a day of a "
            "vertical or mixed one is worth more; state the hours of each weekday "
            "in Employment.work_pattern (WorkPattern.weekday_hours)"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="work_pattern",
        capability="absence",
        blocks=False,
    )


def hour_notices(
    event: AbsenceEvent, terms: HourlyTerms
) -> tuple[CalculationIssue, ...]:
    """Return the notices of an absence of hours without the caller's rate.

    Args:
        event: An unpaid absence.
        terms: The hourly terms of the run, with the ``deduction`` of the event.

    Returns:
        None for an absence in days or in a month without any pay, which is not
        divided.
    """
    found = terms.deduction
    if event.working_days is not None or (found is not None and found.whole_month):
        return ()
    issues = (_without_clause(event, terms), _of_unstated_days(event, terms))
    return tuple(issue for issue in issues if issue is not None)
