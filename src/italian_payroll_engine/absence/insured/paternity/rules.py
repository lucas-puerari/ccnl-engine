"""The INPS indemnity of the days of a compulsory paternity leave."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.base.rules import run_daily_base
from italian_payroll_engine.absence.insured.days.rules import deducted_days
from italian_payroll_engine.absence.insured.maternity.holiday.rules import holiday_quota
from italian_payroll_engine.absence.insured.paternity.models import statutory_days
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.compensation.proration.rules import SUNDAY
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.inputs import PaternityLeaveEvent
    from italian_payroll_engine.absence.insured.models import (
        MaternityHoliday,
        PaternityRates,
    )
    from italian_payroll_engine.absence.insured.paternity.models import PaternityRules
    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["employer_split", "full_pay", "paternity_pay"]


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
                        holiday.rate * holiday_quota(pay, day)
                        - rates.indemnity_rate * daily,
                        Decimal(0),
                    )
                )
                for day in days
                if day in holidays and day.weekday() != SUNDAY
            ),
            Decimal(0),
        )
    return InsuredPay(units, deduction, indemnity, len(days), integration)


def full_pay(pay: InsuredPay, clause: RuleProvenance | None) -> InsuredPay:
    """Bring the days INPS pays to the whole pay, for a CCNL that owes it.

    Args:
        pay: The amounts of the days INPS pays, the deduction within the month.
        clause: The clause that owes the whole pay, ``None`` without one.

    Returns:
        ``pay`` with the difference between the pay taken off and the INPS
        indemnity as the integration, when it is above the one already owed.
    """
    if clause is None:
        return pay
    missing = pay.deduction - pay.indemnity
    return replace(pay, integration=max(pay.integration, missing))


def employer_split(
    event: PaternityLeaveEvent, rules: PaternityRules | None, span: tuple[date, date]
) -> tuple[tuple[date, ...], tuple[date, ...]]:
    """Return the days of the run INPS pays and those the employer pays.

    The statutory days are the first ten of the leave, twenty for a multiple
    birth, counted after ``days_taken_before``; a CCNL that adds days
    (:class:`PaternityRules`) pays the next ones from its ``effective_from``.

    Returns:
        The INPS days and the employer days within ``span``, each in order.

    Raises:
        InvalidInputError: When a day of the leave is past both, or in the
            CCNL's days before they take effect: no one pays it, and the
            first run the leave touches refuses it.
    """
    days = event.days_within(*span)
    law = statutory_days(event.multiple_birth)
    before = event.days_taken_before
    statutory = max(law - before, 0)
    inps = event.days[:statutory]
    added = 0 if rules is None else rules.employer_days
    # The CCNL's days follow the law's, both counted after the days before.
    slot = event.days[statutory : max(law + added - before, 0)]
    own = () if rules is None else tuple(d for d in slot if d >= rules.effective_from)
    # Every day of the leave, not only the run's: the first run refuses it.
    untitled = [d for d in event.days if d not in inps and d not in own]
    if untitled:
        msg = (
            f"PaternityLeaveEvent: {len(untitled)} day(s) from {untitled[0]} are past "
            f"the {law} days INPS pays and the {added} the CCNL adds in force, "
            f"counting {before} taken before: no one pays them"
        )
        raise InvalidInputError(
            msg, field="PaternityLeaveEvent.days", feature="paternity_leave"
        )
    return tuple(d for d in days if d in inps), tuple(d for d in days if d in own)
