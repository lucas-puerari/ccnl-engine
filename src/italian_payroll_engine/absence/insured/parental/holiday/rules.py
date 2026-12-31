"""Optional-leave holiday supplement after the INPS and CCNL daily shares."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.maternity.holiday.rules import holiday_quota
from italian_payroll_engine.compensation.proration.rules import SUNDAY
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.maternity.holiday.rules import (
        MaternityHoliday,
    )
    from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
    from italian_payroll_engine.absence.insured.parental.top_up.rules import (
        ParentalTopUp,
    )
    from italian_payroll_engine.absence.insured.rules import MonthPay


def parental_target(maternity: MaternityRules | None) -> MaternityHoliday | None:
    """Return the holiday target of the optional leave, if the CCNL has one.

    Returns:
        ``maternity.parental_holiday``, or ``None`` without maternity rules.
    """
    return None if maternity is None else maternity.parental_holiday


def covered_parental_holidays(
    target: MaternityHoliday | None,
    first: date,
    last: date,
    patron_saint_day: str | None,
) -> frozenset[date]:
    """Return the dates covered by an optional-leave holiday clause.

    Returns:
        Covered dates, or none without a holiday target.
    """
    return (
        frozenset()
        if target is None
        else target.holidays(first, last, patron_saint_day)
    )


def _covers(target: MaternityHoliday | None, day: date) -> bool:
    """Whether the clause tops up ``day``.

    Returns:
        ``True`` for a weekday, and for a Sunday when the clause covers them.
    """
    return day.weekday() != SUNDAY or (target is not None and target.includes_sundays)


def parental_holiday_units(
    holidays: frozenset[date],
    in_span: list[date],
    rates: dict[date, Decimal | None],
    target: MaternityHoliday | None = None,
) -> int:
    """Count the indemnified holidays of the optional leave the clause covers.

    Returns:
        The number of holiday days carrying the employer supplement.
    """
    return sum(
        day in in_span and _covers(target, day) and rates.get(day) is not None
        for day in holidays
    )


def parental_holiday_extra(
    target: MaternityHoliday | None,
    first: date,
    last: date,
    pay: MonthPay,
    daily: Decimal,
    rates: dict[date, Decimal | None],
    topped_up: list[date],
    top_up: ParentalTopUp | None,
    sixth_days: list[date],
    sixth: MaternityRules | None,
    holidays: frozenset[date],
) -> Decimal:
    """Return the remaining employer share on holidays inside optional leave.

    Returns:
        The sum of daily shortfalls to the contractual daily quota.
    """
    if target is None:
        return Decimal(0)
    sixth_rate = (
        Decimal(0)
        if sixth is None or sixth.next_integration_rate is None
        else sixth.next_integration_rate
    )
    supplements = (
        {}
        if top_up is None
        else {
            day: top_up.due(day, rates[day] or Decimal(0), daily, pay)
            for day in topped_up
        }
    )
    extra = Decimal(0)
    for day in holidays:
        if (
            not first <= day <= last
            or not _covers(target, day)
            or rates.get(day) is None
        ):
            continue
        insurer = (rates[day] or Decimal(0)) * daily
        ordinary = supplements.get(day, Decimal(0))
        if day in sixth_days:
            ordinary = max(ordinary, sixth_rate * daily - insurer, Decimal(0))
        quota = holiday_quota(pay, day)
        extra += max(target.rate * quota - insurer - ordinary, Decimal(0))
    return money(extra)
