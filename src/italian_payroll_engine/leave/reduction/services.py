"""Accrual of banked working-time reductions, separate from overtime."""

from __future__ import annotations

from calendar import monthrange
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.leave.accrual.absence.services import month_absences
from italian_payroll_engine.leave.hours.services import day_ratio
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.leave.balance.models import LeaveAccount
    from italian_payroll_engine.leave.reduction.models import BankedReduction
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_TWELVE = Decimal(12)


def reduction_rate(
    rule: BankedReduction, request: PeriodCalculationRequest
) -> tuple[Decimal, tuple[CalculationIssue, ...]]:
    """Select the annual credit according to the worker's schedule and election.

    Returns:
        The annual hours and any notice about an unstated election.
    """
    week = request.full_time_weekly_hours
    if week is not None and week.value in rule.excluded_weeks:
        return Decimal(0), ()
    roles = request.roles or frozenset()
    for role, schedule in rule.schedules.items():
        if role in roles:
            return schedule.annual_hours, ()
    if rule.mandatory_from <= request.period_id.year <= rule.mandatory_through:
        return rule.mandatory_hours, ()
    if rule.weekly_role in roles:
        return Decimal(0), ()
    if rule.bank_role in roles:
        return rule.annual_hours, ()
    return rule.annual_hours, (
        CalculationIssue(
            code="working_time_reduction_election_not_stated",
            message="Annual election unstated; credit the working-time reduction bank.",
            status=CalculationStatus.PROVISIONAL,
            fact="roles",
            blocks=False,
        ),
    )


def reduction_share(request: PeriodCalculationRequest) -> Decimal:
    """Weight employment days by their ordinary hours.

    Returns:
        The fraction of a full-time calendar month served.
    """
    month = request.period_id
    first = date(month.year, month.month, 1)
    last = first.replace(day=monthrange(month.year, month.month)[1])
    period = request.employment_period
    pattern = request.work_pattern
    if pattern is not None and pattern.idle_days(first, last):
        return Decimal(0)
    if period is None:
        start, end = first, last
    else:
        start = max(first, period.started_on)
        end = min(last, period.ended_on or last)
    days = (start + timedelta(days=n) for n in range((end - start).days + 1))
    return sum((day_ratio(request, day) for day in days), Decimal(0)) / last.day


def accrue_reduction(
    account: LeaveAccount, rule: BankedReduction, ctx: RunContext
) -> tuple[LeaveAccount, tuple[CalculationIssue, ...]]:
    """Credit a twelfth of the applicable annual hours, scaled by service.

    Returns:
        The updated leave account and any notice about the election.
    """
    request = ctx.request
    hours, issues = reduction_rate(rule, request)
    if rule.skip_wholly_unpaid_month and month_absences(ctx, frozenset()).share == 1:
        return account, issues
    if not hours:
        return account, issues
    return account.credited(
        LeaveBucket.WORKING_TIME_REDUCTION,
        request.period_id.year,
        hours * reduction_share(request),
        exact=True,
    ), issues


def reduction_cashout_notice(left: Decimal) -> tuple[CalculationIssue, ...]:
    """Explain the declared reading used to pay residual reduction twelfths.

    Returns:
        A notice with the hours paid, or nothing without any.
    """
    if left <= 0:
        return ()
    hours = (left / _TWELVE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return (
        CalculationIssue(
            code="working_time_reduction_cashout_reading",
            message=(
                f"{hours} unused working-time reduction hours paid at ordinary "
                "hourly pay on exit: our reading of the agreement, which does not "
                "expressly settle this balance"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.RULE,
            blocks=False,
        ),
    )
