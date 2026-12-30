"""The former holidays a CCNL still pays to a worker paid by the hour.

Edilizia ANCE art. 17: "Per la festività soppressa del 4 novembre, agli operai
è corrisposto dall'impresa un trattamento economico nella misura di otto ore
della retribuzione calcolata sugli elementi di cui al punto 4) dell'art. 24".
It is none of the holidays of point 3 of the article, the only ones in the
bases of the 4.95% and of the 18.5% (arts. 5-bis and 18): it is paid apart.
"""

from __future__ import annotations

import calendar
from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.month.room.rules import absent_days
from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.compensation.hourly.base.rules import (
    eligible,
    hourly_elements,
    percentage_base,
)
from italian_payroll_engine.compensation.sunday_holiday.posting.services import (
    SundayHoliday,
    posted,
)
from italian_payroll_engine.compensation.sunday_holiday.rules import clause_of, employed
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["former_holidays_by_the_hour"]


def _due(ctx: RunContext, codes: tuple[str, ...]) -> list[date]:
    """Return the former holidays of the month the worker is owed.

    Returns:
        The days of ``codes`` in the month and in the employment; one in a
        sickness or an injury is owed, one in another suspension is not.
    """
    year, month = ctx.request.period_id.year, ctx.request.period_id.month
    span = (
        date(year, month, 1),
        date(year, month, calendar.monthrange(year, month)[1]),
    )
    events = tuple(e for e in ctx.request.events if not isinstance(e, WorkInjuryEvent))
    away = absent_days(events, span)
    days = (date.fromisoformat(f"{year}-{code}") for code in codes)
    return [d for d in days if d.month == month and d not in away and employed(ctx, d)]


def former_holidays_by_the_hour(ctx: RunContext) -> SundayHoliday:
    """Return the pay of the former holidays of a worker paid by the hour.

    Each is the hours of a holiday (``hourly_pay.holiday_hours``, in proportion
    for a part-time worker) at the elements the first percentage is on.

    Returns:
        The earning, entry and decision; nothing without such a day in the
        month, or for a run that does not pay the hours of the month.
    """
    clause = clause_of(ctx)
    codes = () if clause is None else clause.former_days_by_hour
    basis, spec = ctx.proration.hourly, ctx.contract.ccnl.parameters.hourly_pay
    if not codes or basis is None or spec is None or not ctx.proration.posts_pay:
        return SundayHoliday()
    per_day = spec.holiday_hours_of(ctx.request.level_code)
    days = _due(ctx, codes)
    if per_day is None or not spec.percentages or not days:
        return SundayHoliday()
    day = ctx.contract.tctx.competence
    ccnl = ctx.contract.ccnl
    with rule_scope(ruleset=ccnl.meta.ccnl_id, feature="base_salary"):
        divisor = ccnl.parameters.hourly_divisor.value_at(day)
    first, full = spec.percentages[0], ctx.full_time_chain
    hours = per_day * len(days) * basis.divisor / divisor
    paid = full.prorated(hours, divisor, in_cents=basis.in_cents)
    by_hour = hourly_elements(full, day, partial(eligible, first))
    amount = money(percentage_base(paid, first) + by_hour * hours)
    return posted(
        ctx,
        (
            "former_holiday",
            Decimal(len(days)),
            amount,
            "Festività soppressa",
        ),
        "former_holiday_by_the_hour",
        {
            "days": ",".join(d.isoformat() for d in days),
            "hours": hours,
        },
    )
