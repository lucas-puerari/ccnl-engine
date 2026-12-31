"""What a yearly bonus is worth, which year it pays and whom it covers."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.cohort.rules import hire_date
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.components.rules import (
    cash_pay,
    individual,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.holiday_bonus.models import HolidayBonus
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["bonus_base", "covers", "full_year", "last_month", "measure", "schedule"]

_ZERO = Decimal(0)
_MINUTES_AN_HOUR = 60


def bonus_base(chain: MonthlyPayChain, clause: HolidayBonus) -> Decimal:
    """Return the monthly elements the bonus is a share of.

    Returns:
        The minimo of ``chain`` and its allowances whose code the clause
        lists; the seniority and the other allowances stay out.
    """
    listed = (v for a, v in chain.allowances if a.code in clause.base_allowances)
    return chain.base + sum(listed, _ZERO)


def _whole_pay(ctx: RunContext) -> Decimal:
    """Return the monthly pay an hour is taken from.

    Returns:
        The minimo, the seniority, the cash allowances of the CCNL and the
        individual elements of the regular chain.
    """
    chain = ctx.regular_chain
    return cash_pay(chain) + sum((v for _, v in individual(chain)), _ZERO)


def full_year(ctx: RunContext, clause: HolidayBonus) -> Decimal:
    """Return the bonus of a full year of service, unrounded.

    Returns:
        The rate of the monthly elements, or the minutes of the hourly pay of
        the regular chain.
    """
    if clause.minutes is None:
        return bonus_base(ctx.regular_chain, clause) * present(clause.rate)
    divisor = ctx.contract.ccnl.parameters.hourly_divisor.value_at(
        ctx.contract.tctx.competence
    )
    hour = _whole_pay(ctx) / Decimal(divisor)
    return hour * clause.minutes / _MINUTES_AN_HOUR


def last_month(clause: HolidayBonus) -> int:
    """Return the month the window of the bonus ends with.

    Returns:
        The payment month for a bonus of the calendar year, else the one
        before it.
    """
    return clause.payment_month - (0 if clause.calendar_year else 1)


def schedule(clause: HolidayBonus) -> ExtraMonthSchedule:
    """Return the window of the bonus as an extra-month schedule.

    Returns:
        A schedule whose window is the twelve months that end with
        :func:`last_month`.
    """
    return ExtraMonthSchedule(
        kind=ExtraMonthKind.THIRTEENTH,
        name=clause.name.lower(),
        payment_month=last_month(clause),
        accrual_window_start_month=last_month(clause) % 12 + 1,
    )


def covers(ctx: RunContext, clause: HolidayBonus) -> bool:
    """Whether ``clause`` pays the worker of the run.

    Returns:
        :meth:`HolidayBonus.covers` for the hire date, the category and the
        roles of the worker.
    """
    request = ctx.request
    hired = hire_date(request.employment_period, request.seniority)
    return clause.covers(hired, ctx.worker_category, request.roles)


def measure(ctx: RunContext, clause: HolidayBonus) -> dict[str, Decimal | str]:
    """Return what the bonus of a full year is computed from.

    Returns:
        The monthly pay and the rate or the minutes.
    """
    if clause.minutes is None:
        monthly = bonus_base(ctx.regular_chain, clause)
        return {"monthly": monthly, "rate": str(clause.rate)}
    return {
        "monthly": _whole_pay(ctx),
        "minutes": str(clause.minutes),
    }
