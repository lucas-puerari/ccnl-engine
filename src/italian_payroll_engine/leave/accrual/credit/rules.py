"""The share of a twelfth a month of service credits under a month rule."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.extra_month.cumulated.rules import cumulated_rateos
from italian_payroll_engine.leave.types import MonthCredit

if TYPE_CHECKING:
    from italian_payroll_engine.leave.accrual.models import MonthService

__all__ = ["TWENTY_SIX", "month_credit", "paid_month_credit"]

#: Working days of a month counted in twenty-sixths.
TWENTY_SIX = 26
#: The month rules that sum the days of the fractions of the year.
_CUMULATING = frozenset({MonthCredit.CUMULATED, MonthCredit.TWENTY_SIXTHS_OR_CUMULATED})


def month_credit(
    rule: MonthCredit | None, service: MonthService, before: int
) -> tuple[Decimal, bool, int]:
    """Return the months the month credits, whether exact, and the days summed.

    Returns:
        ``(months, exact, fraction_days)``: a whole month always credits
        one; a month fraction follows ``rule``, nothing, inexactly, without
        one; under a cumulating rule its days add to the ``before`` days of
        the fractions of the year and credit the rateos the sum newly
        reaches
        (:func:`~italian_payroll_engine.extra_month.cumulated.rules.cumulated_rateos`);
        under the twenty-sixths rule it credits the working days served over
        26, at most one month; under the calendar one the days served over
        those of the month, under the weekday one those from Monday to Friday
        over the month's; under the rule of the higher of the two, the
        higher of the two credits, its days summed.
    """
    if service.whole:
        return Decimal(1), service.known, before
    if rule is None:
        return Decimal(0), False, before
    if rule in {MonthCredit.CALENDAR_DAYS, MonthCredit.WEEKDAYS_SHARE}:
        days = Decimal(service.served) / service.days
        week = Decimal(service.weekdays) / service.month_weekdays
        part = days if rule is MonthCredit.CALENDAR_DAYS else week
        return part, service.known, before
    share = Decimal(min(service.working, TWENTY_SIX)) / TWENTY_SIX
    if rule is MonthCredit.TWENTY_SIXTHS:
        return share, service.known, before
    if rule in _CUMULATING:
        after = before + service.served
        new = Decimal(int(cumulated_rateos(after) - cumulated_rateos(before)))
        if rule is MonthCredit.TWENTY_SIXTHS_OR_CUMULATED:
            new = max(new, share)
        return new, service.known, after
    credited = rule.credits(service.served, service.days)
    return Decimal(int(credited)), service.known, before


def paid_month_credit(
    rule: MonthCredit | None, employment: MonthService, paid: MonthService, before: int
) -> tuple[Decimal, bool, int]:
    """Return the credit of a month whose days absent mature nothing.

    Under the twenty-sixths rule each day absent takes a twenty-sixth off the
    month: a month of 24 or of 27 working days loses no more and no less than
    the day of the absence (Turismo art. 111 c. 9, "non maturano per i periodi di
    assenza", which art. 225 c. 2 leaves as it is).

    Args:
        rule: How a month fraction counts.
        employment: The month, the absences left in.
        paid: The same month without its days without any pay.
        before: Days of the fractions of the year already summed.

    Returns:
        The credit of :func:`month_credit` on the ``paid`` days; under the
        twenty-sixths rule that of the employment less the days absent, none
        in a month without a paid day.
    """
    if rule is not MonthCredit.TWENTY_SIXTHS:
        return month_credit(rule, paid, before)
    credited, _, summed = month_credit(rule, employment, before)
    absent = Decimal(employment.working - paid.working) / TWENTY_SIX
    left = max(Decimal(0), credited - absent) if paid.served else Decimal(0)
    return left, paid.known, summed
