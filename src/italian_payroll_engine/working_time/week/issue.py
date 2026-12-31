"""Notice of the default six-day week for a working-day calculation."""

from __future__ import annotations

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

SIX_DAY_WEEK = 6


def assumed_week_issue(
    capability: str,
    code: str,
    reason: str,
    alternative: str = "",
    *,
    blocks: bool = True,
) -> CalculationIssue:
    """Report the working-day assumption used when the week is unstated.

    Returns:
        The provisional issue for the calculation using the assumed week.
    """
    return CalculationIssue(
        code=code,
        message=(
            f"{reason} and the week is not stated "
            "(Employment.full_time_week_days): a six-day week is assumed"
            f"{alternative}"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability=capability,
        cause=IssueCause.CONDITION,
        blocks=blocks,
    )
