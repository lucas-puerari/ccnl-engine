"""Day-weighted extra-month ratei when contractual pay is reduced."""

from __future__ import annotations

import calendar
from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual


def with_reduced_pay(
    accrual: ExtraMonthAccrual,
    shares: Mapping[date, Decimal],
    non_accruing: frozenset[date] = frozenset(),
    prior_lost_ratei: Decimal = Decimal(0),
) -> ExtraMonthAccrual:
    """Scale accrued ratei by the known pay share of their calendar days.

    ``prior_lost_ratei`` is the number of ratei lost in earlier months whose
    absence events this request does not carry. A qualifying month is one
    rateo even when only part of its days were employed; only reduced days
    within employment reduce it, over the calendar length of that month. In
    another month a reduced day takes its share of what it accrues by days,
    which is nothing under a rule of whole months.

    Returns:
        The same accrual with the reduced share, never below zero.
    """
    if not accrual.accrued or (not shares and not prior_lost_ratei):
        return accrual
    window = accrual.window
    end = min(window.end, accrual.ended_on or window.end)
    lost = prior_lost_ratei
    for day, share in shares.items():
        if not window.start <= day <= end or day in non_accruing or share >= 1:
            continue
        start = date(day.year, day.month, 1)
        last = calendar.monthrange(day.year, day.month)[1]
        month = replace(
            window,
            start=max(window.start, start),
            end=min(end, date(day.year, day.month, last)),
        )
        qualified = accrual.rule.qualifying_months(
            month, ended_on=end, non_accruing_days=non_accruing
        )
        unit = (
            1 / Decimal(last)
            if qualified
            else accrual.rule.day_units(replace(window, start=day, end=day))
        )
        lost += (1 - share) * unit
    if lost >= accrual.accrued:
        return replace(accrual, months=0, day_units=Decimal(0))
    return replace(
        accrual,
        scale=accrual.scale * (accrual.accrued - lost) / accrual.accrued,
    )
