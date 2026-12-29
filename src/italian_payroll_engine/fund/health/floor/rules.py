"""Whether the least contribution of a fund is owed on a run, and its amount."""

from __future__ import annotations

from calendar import monthrange
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.floor.models import FundFloor
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["floored_share"]

_EURO = Decimal(1)
_WEEKS_A_MONTH = Decimal(52) / 12
_FULL_WEEK = Decimal(40)


def floored_share(ctx: RunContext, fund: ContractualFund, amount: Decimal) -> Decimal:
    """Return the employer share of ``fund``, no less than its least sum.

    Returns:
        ``amount``, or the least sum when higher and owed on the run.
    """
    floor = fund.floor
    rate = None if fund.employer is None else fund.employer.rate
    if floor is None or rate is None or _exempt(ctx, floor):
        return amount
    least = rate.value_at(ctx.contract.tctx.competence) * floor.base
    return max(amount, least.quantize(_EURO, rounding=ROUND_HALF_UP))


def _exempt(ctx: RunContext, floor: FundFloor) -> bool:
    """Whether the month of the run is one the least sum is not asked for.

    The absences are the hours of the worker's own week (52 / 12 weeks a month,
    on the days employed) the run does not pay: a part-timer who works all of
    them has none.

    Returns:
        ``True`` for a worker whose hours are not known, a late hire, an early
        termination or a month with as many hours of absence.
    """
    basis = ctx.proration.hourly
    if basis is None or basis.hours is None:
        return True
    month, period = ctx.request.period_id, ctx.request.employment_period
    days = monthrange(month.year, month.month)[1]
    first, last = 1, days
    span = None if period is None else period.span_in_month(month.year, month.month)
    if span is not None:
        first, last = span[0].day, span[1].day
    if first > floor.started_after or last < floor.ended_before:
        return True
    weekly = ctx.request.weekly_hours
    week = _FULL_WEEK if weekly is None else weekly.value
    due = week * _WEEKS_A_MONTH * (last - first + 1) / days
    return due - basis.hours - (basis.holiday_hours or 0) >= floor.absence_hours
