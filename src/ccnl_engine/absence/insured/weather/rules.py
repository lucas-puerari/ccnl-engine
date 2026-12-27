"""What is due for the hours of a weather stop.

An hour of the wage guarantee is the lower of 80% of the pay of an hour and
the monthly maximum over the hours that can be worked in the month (INPS msg.
17610/2012).  The pay of an hour is the one the worker would have had working:
every cash element of his hour and the percentages of the CCNL on it.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.hourly.base import (
    hourly_elements,
    percentage_hourly_base,
)
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.absence.insured.weather.inputs import WeatherStopEvent
    from ccnl_engine.absence.insured.weather.models import WeatherStopRules
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.compensation.hourly.models import HourlyPercentage
    from ccnl_engine.compensation.models import Allowance

__all__ = ["StopPay", "hour_pay", "month_hours", "stop_pay"]

_ZERO = Decimal(0)
_ONE = Decimal(1)
_SUNDAY = 6
_INPS_WEEK = 6


@dataclass(frozen=True)
class StopPay:
    """What the run pays for the stops of a month.

    Attributes:
        hours: Hours of integration.
        advanced_hours: Those the employer advances.
        advance: The integration of those hours, net of the share INPS takes.
        site_hours: Hours on the site the employer pays up to the whole pay.
        difference: What it pays for them.
        unstated: Days past the threshold whose hours on the site the caller
            does not state.
    """

    hours: Decimal
    advanced_hours: Decimal
    advance: Decimal
    site_hours: Decimal
    difference: Decimal
    unstated: tuple[date, ...]


def hour_pay(
    chain: MonthlyPayChain,
    percentages: tuple[HourlyPercentage, ...],
    divisor: Decimal,
    day: date,
    *,
    in_tfr: bool = False,
) -> Decimal:
    """Return the pay of an hour of work, not rounded.

    Args:
        chain: Full-time pay chain of the worker.
        percentages: The percentages of the CCNL due on his hours.
        divisor: Hours the monthly pay is of.
        day: Competence day.
        in_tfr: Whether to count only what enters the TFR base.

    Returns:
        The cash elements over ``divisor``, those quoted by the hour and the
        percentages.
    """

    def counted(allowance: Allowance) -> bool:
        return not allowance.in_kind and (allowance.tfr_relevant or not in_tfr)

    monthly = sum((v for a, v in chain.allowances if counted(a)), _ZERO)
    pay = (chain.base + chain.seniority + monthly) / divisor
    pay += hourly_elements(chain, day, counted)
    for percentage in percentages:
        if percentage.tfr_relevant or not in_tfr:
            base = percentage_hourly_base(chain, percentage, divisor, day)
            pay += base * percentage.rate.value_at(day)
    return pay


def month_hours(day: date, weekly: Decimal, week_days: int, *, whole: bool) -> Decimal:
    """Return the hours that can be worked in the month of ``day``.

    Args:
        day: A day of the month.
        weekly: Full-time weekly hours.
        week_days: Working days of the week, from Monday.
        whole: Whether the worker is employed for the whole month.

    Returns:
        The hours of its working days, a holiday among them; for a worker
        hired or gone in the month a sixth of the week for every day but
        Sundays (INPS msg. 17610/2012 par. 2).
    """
    days = calendar.monthrange(day.year, day.month)[1]
    weekdays = [day.replace(day=n + 1).weekday() for n in range(days)]
    if whole:
        return weekly / week_days * sum(1 for x in weekdays if x < week_days)
    return weekly / _INPS_WEEK * sum(1 for x in weekdays if x != _SUNDAY)


def stop_pay(
    event: WeatherStopEvent,
    rules: WeatherStopRules,
    hour: Decimal,
    integration: Decimal,
    worker_share: Decimal,
) -> StopPay:
    """Return what is due for the stops of ``event``.

    Args:
        event: The stops of the month.
        rules: The clauses of the CCNL.
        hour: Pay of an hour of work.
        integration: The wage guarantee of an hour, gross.
        worker_share: Share INPS takes off it.

    Returns:
        The advance, within the hours the CCNL sets, and the difference
        between ``hour`` and ``integration``, both gross, for the hours on
        the site of the days past the threshold.
    """
    advanced = event.hours
    if rules.advanced_hours is not None:
        room = max(rules.advanced_hours - event.pending_hours, _ZERO)
        advanced = min(advanced, room)
    long = [x for x in event.days if x.hours > rules.whole_pay_over]
    site = sum((x.on_site for x in long if x.on_site is not None), _ZERO)
    return StopPay(
        hours=event.hours,
        advanced_hours=advanced,
        advance=money(integration * advanced * (_ONE - worker_share)),
        site_hours=site,
        difference=money((hour - integration) * site),
        unstated=tuple(x.day for x in long if x.on_site is None),
    )
