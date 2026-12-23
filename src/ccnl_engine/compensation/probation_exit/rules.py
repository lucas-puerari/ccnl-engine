"""The day an exit during the probation is paid to."""

from __future__ import annotations

import calendar
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.sickness.window.rules import months_after

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.compensation.probation_exit.models import ProbationExitPay
    from ccnl_engine.employment.period.inputs import EmploymentPeriod

__all__ = ["paid_until", "probation_unknown"]

_HALF = 15


def paid_until(
    clause: ProbationExitPay | None, period: EmploymentPeriod | None, last: date
) -> date | None:
    """Return the day the pay of the month runs to, past the last day.

    Args:
        clause: The clause of the CCNL, if it has one.
        period: The employment, with its end and its probation.
        last: Last employed day of the month.

    Returns:
        The 15th for an end by the 15th, the last day of the month after it;
        ``None`` for an end outside the probation or a CCNL without the
        clause.
    """
    if clause is None or period is None or period.ended_on != last:
        return None
    if period.probation_until is None or last > period.probation_until:
        return None
    if last.day <= _HALF:
        return last.replace(day=_HALF)
    return last.replace(day=calendar.monthrange(last.year, last.month)[1])


def probation_unknown(
    clause: ProbationExitPay | None, period: EmploymentPeriod | None, last: date
) -> CalculationIssue | None:
    """Return the notice of an early exit whose probation is not stated.

    Returns:
        A notice for an employment that ends on ``last``, within the longest
        probation of the CCNL, without ``probation_until``; else ``None``.
    """
    if clause is None or period is None or period.ended_on != last:
        return None
    if period.probation_until is not None:
        return None
    if last >= months_after(period.started_on, clause.longest_months):
        return None
    return CalculationIssue(
        code="probation_exit_unknown",
        capability="base_salary",
        message=(
            "the CCNL pays an employment ended during the probation to the half "
            "or to the end of the month: the run pays the days employed; state "
            "EmploymentPeriod.probation_until if the worker was on probation"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="probation_until",
        blocks=False,
    )
