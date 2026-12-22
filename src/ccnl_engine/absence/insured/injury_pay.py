"""The pay of the days of a workplace injury: deduction, INAIL and the CCNL.

Split from :mod:`ccnl_engine.absence.insured.rules`: the day of the injury
and the carenza the employer pays, the INAIL indemnity and the CCNL top-up
of the days the insurer pays.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.injury_integration import (
    holiday_extra,
    injury_offset,
    integration_target,
    tops_up,
)
from ccnl_engine.absence.insured.rules import InsuredPay, MonthPay
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from ccnl_engine.absence.insured.models import (
        InjuryRates,
        InjuryRules,
    )

__all__ = ["injury_pay"]

_ZERO = Decimal(0)


def _days(first: date, last: date) -> int:
    return max((last - first).days + 1, 0)


def injury_pay(
    first: date,
    last: date,
    injury_on: date,
    pay: MonthPay,
    hourly_divisor: Decimal,
    weekly_hours: Decimal,
    rates: InjuryRates,
    rules: InjuryRules | None,
    holidays: frozenset[date] = frozenset(),
) -> InsuredPay:
    """Return the deduction, the waiting period, the INAIL share and the top-up.

    Args:
        first: First day of the inability in the month (the injury day
            when it falls in it).
        last: Last day of the inability in the month.
        injury_on: Day of the injury.
        pay: The pay of the month.
        hourly_divisor: CCNL monthly hours, for the hourly earnings.
        weekly_hours: Normal weekly hours, for the daily base.
        rates: The statutory measures.
        rules: The CCNL treatment, ``None`` for the statutory one.
        holidays: Covered national weekday holidays of the injury episode.

    Returns:
        The amounts, each rounded to the cent.
    """
    after = max(first, injury_on + timedelta(days=1))
    units, deduction = pay.deducted(after, last)
    waiting_end = injury_on + timedelta(days=rates.carenza_days)
    carenza_units, _ = pay.deducted(after, min(last, waiting_end))
    carenza_rate = rates.carenza_rate
    if rules is not None and rules.carenza_rate is not None:
        carenza_rate = max(rules.carenza_rate, carenza_rate)
    owed_waiting = pay.owed(after, min(last, waiting_end))
    carenza = money(carenza_rate * owed_waiting)
    indemnified_from = max(after, waiting_end + timedelta(days=1))
    daily = pay.monthly / hourly_divisor * weekly_hours / Decimal(rates.weekly_days)
    indemnity = covered = _ZERO
    insured = rules is None or rules.inail_indemnity
    day = indemnified_from
    while insured and day <= last:
        share = rates.rate_on((day - injury_on).days) * daily
        indemnity += share
        if rules is None or tops_up(rules, injury_on, day):
            covered += share
        day += timedelta(days=1)
    indemnity = money(indemnity)
    days = _days(indemnified_from, last)
    integration = _ZERO
    if rules is not None and days:
        target = integration_target(
            rules,
            pay,
            injury_on,
            indemnified_from,
            last,
            pay.owed(after, last) - owed_waiting,
        )
        if target is not None:
            insurer = injury_offset(money(covered), rules, pay)
            integration = money(max(target - insurer, _ZERO))
    if rules is not None and rules.holiday is not None:
        integration += holiday_extra(
            rules,
            rates,
            pay,
            injury_on,
            first,
            last,
            waiting_end,
            daily,
            holidays,
            rules.holiday,
        )
    return InsuredPay(
        units,
        deduction,
        indemnity,
        days,
        integration,
        carenza,
        carenza_units,
    )
