"""Notice of a whole unpaid day priced where the agreement is silent."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.policies import declared_day_rules
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

DECLARED_DAILY_QUOTA = CalculationIssue(
    code="absence_declared_daily_quota",
    message=(
        "The agreement does not state the daily quota. The engine used 1/30 of "
        "the monthly pay as a declared reading. You can state another hourly "
        "or daily rate (for a daily rate, enter the total for the stated days "
        "divided by the event hours as AbsenceEvent.hourly_rate)."
    ),
    status=CalculationStatus.PROVISIONAL,
    capability="absence",
    cause=IssueCause.CONDITION,
    blocks=False,
)


def declared_day_notices(
    event: AbsenceEvent, terms: HourlyTerms
) -> tuple[CalculationIssue, ...]:
    """Report when an ordinary whole-day deduction uses the declared quota.

    Returns:
        The non-blocking notice, or nothing if the quota does not apply.
    """
    found = terms.deduction
    if found is not None and found.whole_month:
        return ()
    return (DECLARED_DAILY_QUOTA,) if declared_day_rules(event, terms) else ()
