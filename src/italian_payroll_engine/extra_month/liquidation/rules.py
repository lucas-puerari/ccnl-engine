"""Apply a signed forfeiture of unpaid thirteenth ratei on disciplinary exit."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.period.causes.types import TerminationCause
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def disciplinary_exit(ccnl: CCNL, period: EmploymentPeriod | None) -> bool | None:
    """Distinguish disciplinary dismissal from resignation and other exits.

    Returns:
        Whether the signed exclusion applies; None for unstated discipline.
    """
    if ccnl.parameters.thirteenth_disciplinary_exit is None or period is None:
        return False
    return (
        period.disciplinary_dismissal
        if period.ended_by is TerminationCause.DISMISSAL
        else False
    )


def disciplinary_on_or_after_exit(
    request: PeriodCalculationRequest, ccnl: CCNL
) -> bool:
    """Protect prior months' planned payments even when a later exit is known.

    Returns:
        Whether the current period is at or after a disciplinary dismissal.
    """
    period = request.employment_period
    day = None if period is None else period.ended_on
    return (
        day is not None
        and (request.period_id.year, request.period_id.month) >= (day.year, day.month)
        and disciplinary_exit(ccnl, period) is True
    )


def excluding_thirteenth(
    accruals: tuple[ExtraMonthAccrual, ...], exclude: bool | None
) -> tuple[ExtraMonthAccrual, ...]:
    """Leave the fourteenth and any non-forfeited ratei untouched.

    Returns:
        All ratei except an expressly forfeited thirteenth.
    """
    if exclude is not True:
        return accruals
    return tuple(a for a in accruals if a.kind is not ExtraMonthKind.THIRTEENTH)


def exit_notice(
    request: PeriodCalculationRequest, ccnl: CCNL
) -> tuple[CalculationIssue, ...]:
    """Notify unstated disciplinary grounds only on a termination month.

    Returns:
        A nonblocking notice if unpaid ratei are retained by assumption.
    """
    period = request.employment_period
    day = None if period is None else period.ended_on
    source = ccnl.parameters.thirteenth_disciplinary_exit
    if (
        source is None
        or day is None
        or (day.year, day.month) != (request.period_id.year, request.period_id.month)
        or disciplinary_exit(ccnl, period) is not None
    ):
        return ()
    return (
        CalculationIssue(
            code="thirteenth_disciplinary_reason_unstated",
            capability="base_salary",
            message=(
                "Unpaid thirteenth ratei are retained: state "
                "EmploymentPeriod.disciplinary_dismissal if the exit was disciplinary."
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            fact="disciplinary_dismissal",
            source=source.location,
            blocks=False,
        ),
    )
