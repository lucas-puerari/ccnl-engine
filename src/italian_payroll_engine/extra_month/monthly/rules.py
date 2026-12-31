"""Count the ratei a month pays, and take them out of the extra month.

The days of a month paid this way accrue no rateo of the extra month paid later:
the state keeps them with the other days of its window, so the July and December
runs and the end of the employment pay only the months left.
"""

from __future__ import annotations

import calendar
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.days.rules import absence_days
from italian_payroll_engine.extra_month.monthly.inputs import MonthlyRateiEvent

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.employment.fact.inputs import WorkPattern
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.extra_month.models import MonthAccrualRule
    from italian_payroll_engine.extra_month.schedule.models import ExtraMonthSchedule

__all__ = ["month_ratei", "monthly_days"]


def _month(day: date) -> frozenset[date]:
    """Return the days of the month of ``day``.

    Returns:
        Its first to its last day.
    """
    last = calendar.monthrange(day.year, day.month)[1]
    return frozenset(absence_days(day.replace(day=1), day.replace(day=last)))


def monthly_days(events: Iterable[WorkEvent]) -> frozenset[date]:
    """Return the days whose ratei their own month pays.

    Returns:
        The days of the month of each :class:`MonthlyRateiEvent`.
    """
    return frozenset(
        day
        for event in events
        if isinstance(event, MonthlyRateiEvent)
        for day in _month(event.event_date)
    )


def month_ratei(
    extras: Iterable[ExtraMonthSchedule],
    month: date,
    employment: EmploymentPeriod | None,
    rule: MonthAccrualRule,
    non_accruing: frozenset[date] = frozenset(),
    pattern: WorkPattern | None = None,
) -> tuple[ExtraMonthAccrual, ...]:
    """Return the rateo of each extra month the month of ``month`` matures.

    Args:
        extras: The extra months of the CCNL.
        month: A day of the month.
        employment: The employment period.
        rule: Month-qualification rule of the CCNL.
        non_accruing: Days that accrue nothing.
        pattern: Work pattern of a vertical part time.

    Returns:
        One accrual for each extra month, of the month alone.
    """
    days = _month(month)
    accruals = []
    for extra in extras:
        year = month.year + (month.month > extra.payment_month)
        window = extra.accrual_window(year)
        others = frozenset(absence_days(window.start, window.end)) - days
        accruals.append(
            ExtraMonthAccrual.of(
                extra,
                year,
                employment,
                non_accruing_days=non_accruing | others,
                rule=rule,
                pattern=pattern,
            )
        )
    return tuple(accruals)
