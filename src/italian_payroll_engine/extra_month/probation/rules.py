"""Apply signed exclusions of additional months on probation exit."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.extra_month.probation.models import (
        ProbationExitExclusion,
    )
    from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind


def probation_exit_exclusion(
    clause: ProbationExitExclusion | None, period: EmploymentPeriod | None
) -> ProbationExitExclusion | None:
    """Check whether the signed exclusion is operative on the day of exit.

    Returns:
        The clause for an exit in probation, including its last day, or None.
    """
    if clause is None or period is None:
        return None
    end, until = period.ended_on, period.probation_until
    if end is None or until is None or not clause.valid_from <= end <= until:
        return None
    return clause


def excludes_ordinary(
    clause: ProbationExitExclusion | None, kind: ExtraMonthKind
) -> bool:
    """Check whether an operative exclusion also denies the ordinary run.

    Returns:
        Whether the installment is named and not limited to settlement.
    """
    return clause is not None and not clause.settlement_only and kind in clause.kinds
