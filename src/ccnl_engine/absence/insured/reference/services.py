"""The contractual pay of an earlier day the absences of the run are measured on."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.second_level.inputs import SecondLevelAgreement

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["february_pay", "minimum_moved"]

_FEBRUARY = 2


def _territorial(ctx: RunContext, day: date) -> list[Decimal]:
    """Return the elements of the contratto provinciale in force on ``day``.

    Returns:
        Their full-time monthly amounts for the level of the run.
    """
    return [
        e.monthly
        for e in ctx.request.employer.second_level_elements
        if e.agreement is SecondLevelAgreement.TERRITORIAL
        and e.applies_to(ctx.request.level_code, day)
    ]


def february_pay(ctx: RunContext) -> Decimal | None:
    """Return the contractual monthly wage of 1 February of the run's year.

    The minimo of the level and the elements of the contratto provinciale, full
    time, without the increments.

    Returns:
        ``None`` when the table does not reach that day, or when the employer
        states an element of today and none of that day.
    """
    day = date(ctx.cp.year, _FEBRUARY, 1)
    period = ctx.contract.level.base_salary.period_at(day)
    if period is None or period.value is None:
        return None
    then = _territorial(ctx, day)
    if not then and _territorial(ctx, ctx.contract.tctx.competence):
        return None
    return period.value + sum(then, Decimal(0))


def minimum_moved(ctx: RunContext) -> bool:
    """Whether the minimo of the level is not that of the month before.

    Returns:
        ``True`` in the month of a new table, when the provincial wages of the
        operai agricoli rise too.
    """
    pay, day = ctx.contract.level.base_salary, ctx.contract.tctx.competence
    before = pay.period_at(day.replace(day=1) - timedelta(days=1))
    return before is not None and before.value != pay.value_at(day)
