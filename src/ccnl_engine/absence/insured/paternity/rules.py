"""The INPS indemnity of the days of a compulsory paternity leave."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.base.rules import run_daily_base
from ccnl_engine.absence.insured.days.rules import deducted_days
from ccnl_engine.absence.insured.paternity.models import statutory_days
from ccnl_engine.absence.insured.rules import InsuredPay
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.absence.insured.inputs import PaternityLeaveEvent
    from ccnl_engine.absence.insured.models import MaternityHoliday, PaternityRates
    from ccnl_engine.absence.insured.paternity.models import PaternityRules
    from ccnl_engine.absence.insured.rules import MonthPay

__all__ = ["employer_split", "paternity_pay"]


def paternity_pay(
    days: tuple[date, ...],
    pay: MonthPay,
    rates: PaternityRates,
    rmgg: Decimal | None = None,
    holiday: MaternityHoliday | None = None,
    holidays: frozenset[date] = frozenset(),
) -> InsuredPay:
    """Return the deduction and the INPS indemnity of the paternity days.

    Args:
        days: The days of leave in the month.
        pay: The pay of the month.
        rates: The INPS indemnity.
        rmgg: Daily base of the month before the leave (art. 23);
            ``None`` takes the monthly pay of the run instead.
        holiday: CCNL target, if it covers compulsory paternity.
        holidays: National holidays of the month.

    Returns:
        The amounts, each rounded to the cent.
    """
    units, deduction = deducted_days(pay, days)
    daily = run_daily_base(pay, rates.daily_divisor) if rmgg is None else rmgg
    indemnity = money(rates.indemnity_rate * daily * len(days))
    integration = Decimal(0)
    if holiday is not None:
        integration = sum(
            (
                money(
                    max(
                        holiday.rate * pay.deducted(day, day)[1]
                        - rates.indemnity_rate * daily,
                        Decimal(0),
                    )
                )
                for day in days
                if day in holidays and day.weekday() != 6
            ),
            Decimal(0),
        )
    return InsuredPay(units, deduction, indemnity, len(days), integration)


def employer_split(
    event: PaternityLeaveEvent, rules: PaternityRules | None, span: tuple[date, date]
) -> tuple[tuple[date, ...], tuple[date, ...]]:
    """Return the days of the run INPS pays and those the employer pays.

    The statutory days are the first ten of the leave, twenty for a multiple
    birth; a CCNL that adds days (:class:`PaternityRules`) pays the next ones
    from its ``effective_from``.  Days past both stay INPS days, as before.

    Returns:
        The INPS days and the employer days within ``span``, each in order.
    """
    days = event.days_within(*span)
    if rules is None:
        return days, ()
    statutory = statutory_days(event.multiple_birth)
    added = event.days[statutory : statutory + rules.employer_days]
    own = tuple(d for d in added if d in days and d >= rules.effective_from)
    return tuple(d for d in days if d not in own), own
