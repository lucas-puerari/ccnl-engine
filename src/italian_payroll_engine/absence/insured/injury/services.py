"""The pay of the days of a workplace injury: deduction, INAIL and the CCNL.

Split from :mod:`italian_payroll_engine.absence.insured.rules`: the day of the injury
and the carenza the employer pays, the INAIL indemnity and the CCNL top-up
of the days the insurer pays.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.average.rules import average_top_up
from italian_payroll_engine.absence.insured.inail.earnings.rules import (
    counted_daily,
    monthly_daily,
)
from italian_payroll_engine.absence.insured.inail.rules import netted_apart
from italian_payroll_engine.absence.insured.injury.fund.rules import (
    direct_fund_offset,
)
from italian_payroll_engine.absence.insured.injury.integration.rules import (
    holiday_extra,
    part_integration,
)
from italian_payroll_engine.absence.insured.insurer.services import insured_last
from italian_payroll_engine.absence.insured.payer.rules import advanced_part
from italian_payroll_engine.absence.insured.rules import InsuredPay, MonthPay
from italian_payroll_engine.absence.insured.waiting.rules import (
    unpaid_week_days,
    waiting_days_off,
    waiting_pay,
)
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
    from italian_payroll_engine.absence.insured.models import (
        InjuryRates,
        InjuryRules,
    )

__all__ = ["injury_pay"]

_ZERO = Decimal(0)


def _days(first: date, last: date) -> int:
    return max((last - first).days + 1, 0)


def net_daily(
    daily: Decimal, pay: MonthPay, *, net_basis: bool, event: WorkInjuryEvent | None
) -> Decimal:
    """Return the insurer basis, using a certified net amount when supplied.

    Returns:
        The unchanged gross basis or its contribution-net equivalent.
    """
    if not net_basis:
        return daily
    if event is not None and event.insurer_net_daily_pay is not None:
        return event.insurer_net_daily_pay
    return daily * (1 - pay.employee_rate)


def insurer_basis(
    pay: MonthPay,
    hourly_divisor: Decimal,
    weekly_hours: Decimal,
    rates: InjuryRates,
    rules: InjuryRules | None,
    stated_ratei: Decimal | None,
    event: WorkInjuryEvent | None,
) -> tuple[Decimal, bool]:
    """Find the insurer's daily comparator, including applicable ratei.

    Returns:
        The daily insurer basis and whether the top-up uses contribution-net pay.
    """
    basis = (
        pay.monthly / Decimal(rules.insurer_daily_divisor)
        if rules is not None and rules.insurer_daily_divisor is not None
        else monthly_daily(pay, hourly_divisor, weekly_hours, rates)
    )
    daily = counted_daily(rules, basis, pay.extra_months, stated_ratei)
    net_basis = rules is not None and rules.insurer_net_basis
    return net_daily(daily, pay, net_basis=net_basis, event=event), net_basis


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
    stated_ratei: Decimal | None = None,
    *,
    event: WorkInjuryEvent | None = None,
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
        stated_ratei: Daily pay of the extra months in the INAIL base;
            ``None`` for a twelfth of the daily pay for each of them.
        event: Facts of a direct fund payment when applicable.

    Returns:
        The amounts, each rounded to the cent.
    """
    after = max(first, injury_on + timedelta(days=1))
    waiting_end = injury_on + timedelta(days=rates.carenza_days)
    waiting = after, min(last, waiting_end)
    law = rates.carenza_rate
    off = waiting_days_off(rules, law, pay, injury_on, waiting, holidays)
    deduction_off = off | unpaid_week_days(rules, law, pay, injury_on, waiting)
    units, quota = pay.ordinary(after, last, deduction_off)
    deduction = pay.bounded(quota)
    adjustment = deduction - quota
    carenza_units, _ = pay.deducted(*waiting, off)
    owed_waiting = pay.owed(*waiting, equivalent=True)
    indemnified_from = max(after, waiting_end + timedelta(days=1))
    carenza = money(
        waiting_pay(
            rules,
            law,
            pay,
            injury_on,
            waiting,
            deduction_off,
            adjustment=adjustment if last < indemnified_from else _ZERO,
        )
    )
    daily, net_basis = insurer_basis(
        pay, hourly_divisor, weekly_hours, rates, rules, stated_ratei, event
    )
    days = _days(indemnified_from, insured_last(injury_on, last, rules))
    insured = rules is None or rules.inail_indemnity
    shares = {
        day: rates.rate_on((day - injury_on).days) * daily
        for n in range(days if insured else 0)
        for day in (indemnified_from + timedelta(days=n),)
    }
    indemnity = money(sum(shares.values(), _ZERO))
    integration = _ZERO
    topped_up: frozenset[date] = frozenset()
    rate = rules.integration_rate if rules is not None and rules.average_pay else None
    if rate is not None:
        integration, topped_up = average_top_up(rate, daily, shares)
        integration = money(pay.grossed(integration, net_basis=net_basis))
    parts = (
        netted_apart(rules, rates, pay, injury_on, last)
        if rules is not None and days and rate is None
        else ()
    )
    for part in parts:
        amount, reached = part_integration(
            part,
            pay,
            injury_on,
            (indemnified_from, last),
            pay.owed(after, last, equivalent=True) - owed_waiting,
            shares,
            holidays,
            adjustment=adjustment,
        )
        integration += amount
        topped_up |= reached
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
    fund = None if rules is None else rules.direct_fund_offset
    if fund is not None:
        offset = direct_fund_offset(
            fund, event, pay, waiting_end + timedelta(days=1), shares
        )
        integration = money(max(_ZERO, integration - offset))
    return InsuredPay(
        units,
        deduction,
        indemnity,
        days,
        integration,
        carenza,
        carenza_units,
        topped_up,
        advanced_part(rules, injury_on, shares),
    )
