"""Handler of an extraordinary leave: deduction and INPS indemnity.

The run deducts the days of leave of its month at the CCNL daily quota as
an unpaid absence: out of the INPS and TFR bases (art. 42 c. 5-quinquies
D.Lgs. 151/2001: the leave accrues no TFR; the days are covered by
figurative contributions).  It pays back the INPS indemnity of each
calendar day, posted as ``maternity_item``: the last monthly pay of fixed
and continuous items times the monthly payments of a year over the days of
the year of the day, at most the daily maximum of the year (c. 5-ter).
INPS circ. 64/2001 par. 4: the pay of the month "comprensiva della quota
parte di tredicesima mensilità [...] va moltiplicata per 12 e divisa per
365 giorni (366 se le assenze cadono in un anno bisestile)".  A vertical
part time divides the pay of the month by its paid days, rest days
included (``ExtraordinaryLeaveEvent.last_month_paid_days``); a vertical
run that does not state them is paid on the full-time measure with a
provisional issue naming the fact.
"""

from __future__ import annotations

from calendar import isleap
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.handlers import _decision, _span
from italian_payroll_engine.absence.insured.issue.rules import no_quota
from italian_payroll_engine.absence.insured.posting.services import post_lines
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.absence.payer.rules import day_cover
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.extraordinary.inputs import (
        ExtraordinaryLeaveEvent,
    )
    from italian_payroll_engine.absence.insured.models import ExtraordinaryLeaveRates
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx

__all__ = [
    "CEILING_UNKNOWN",
    "EXTRAORDINARY",
    "LAST_PAY_UNKNOWN",
    "PAID_DAYS_UNKNOWN",
    "_handle_extraordinary_leave",
]

#: Capability of an extraordinary leave.
EXTRAORDINARY = "extraordinary_leave"
#: The leave states no last pay: the indemnity is on the pay of the run.
LAST_PAY_UNKNOWN = "extraordinary_last_pay_unknown"
#: The bundle lists no daily maximum for the year of a day of leave.
CEILING_UNKNOWN = "extraordinary_leave_ceiling_unknown"
#: The paid days of a vertical part time, its daily divisor, are not stated.
PAID_DAYS_UNKNOWN = "extraordinary_paid_days_unknown"
_DEDUCTION = "absence_deduction"
_MONTHS = 12
_DAY = timedelta(days=1)


def _issue(code: str, message: str, fact: str | None = None) -> CalculationIssue:
    return CalculationIssue(
        code=code,
        message=message,
        status=CalculationStatus.PROVISIONAL,
        capability=EXTRAORDINARY,
        fact=fact,
        cause=IssueCause.RULE,
    )


def _indemnity(
    first: date,
    last: date,
    yearly: Decimal,
    rates: ExtraordinaryLeaveRates,
    paid_days: int | None = None,
) -> tuple[Decimal, set[int]]:
    """Return the indemnity of the days ``first``-``last`` and the unknown years.

    Args:
        first: First day of leave of the run.
        last: Last day of leave of the run.
        yearly: The last pay times the monthly payments of a year.
        rates: The statutory maximum of each year.
        paid_days: The paid days of the last month of a vertical part
            time: the day is a twelfth of ``yearly`` over them.

    Returns:
        The sum of each day's indemnity, ``yearly`` over the days of its
        year and at most its year's maximum, rounded to the cent; and the
        years of the days without a known maximum.
    """
    total, unknown = Decimal(0), set()
    day = first
    while day <= last:
        days = paid_days * _MONTHS if paid_days else (366 if isleap(day.year) else 365)
        daily = yearly / days
        ceiling = rates.ceiling(day.year)
        if ceiling is None:
            unknown.add(day.year)
        total += daily if ceiling is None else min(daily, ceiling)
        day += _DAY
    return money(total), unknown


def _handle_extraordinary_leave(
    event: ExtraordinaryLeaveEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the days of the extraordinary leave in the month of the run.

    Returns:
        The items, entries, base deltas, decision and issues of the leave.
    """
    terms = ctx.insured
    span = _span(event, terms, EXTRAORDINARY)
    if terms is None or terms.pay is None:
        return no_quota(EXTRAORDINARY)
    issues: list[CalculationIssue] = []
    last_pay = event.last_fixed_pay
    if last_pay is None:
        last_pay = terms.pay.monthly
        issues.append(
            _issue(
                LAST_PAY_UNKNOWN,
                "INPS pays the extraordinary leave on the last pay of fixed and "
                "continuous items (ExtraordinaryLeaveEvent.last_fixed_pay), "
                "which the leave does not state; the indemnity is computed on "
                "the monthly pay of the run meanwhile",
                "last_fixed_pay",
            )
        )
    yearly = last_pay * (_MONTHS + terms.pay.extra_months)
    paid_days = event.last_month_paid_days if terms.vertical else None
    if terms.vertical and paid_days is None:
        issues.append(
            _issue(
                PAID_DAYS_UNKNOWN,
                "a vertical or mixed part time divides the pay of the month by "
                "its paid days (INPS circ. 64/2001 par. 4; ExtraordinaryLeave"
                "Event.last_month_paid_days), which the leave does not state; "
                "the indemnity is computed on the full-time measure meanwhile",
                "last_month_paid_days",
            )
        )
    amount, unknown = _indemnity(
        *span, yearly, terms.rates.extraordinary_leave, paid_days
    )
    if unknown:
        years = ", ".join(str(y) for y in sorted(unknown))
        issues.append(
            _issue(
                CEILING_UNKNOWN,
                f"the bundle lists no daily maximum of the indemnity for {years}: "
                "the days are paid uncapped",
            )
        )
    units, deduction = terms.pay.taken(*span, equivalent=True)
    days = (span[1] - span[0]).days + 1
    pay = InsuredPay(units, deduction, amount, days)
    effect = post_lines(
        (
            ("abs", -pay.deduction, _DEDUCTION, pay.units),
            ("inps", pay.indemnity, "maternity_item", Decimal(pay.days)),
        ),
        ctx,
    )
    decision = _decision(EXTRAORDINARY, terms, span, pay, modelled=True, advanced=True)
    if issues:
        provisional = CalculationStatus.PROVISIONAL
        decision = replace(decision, status=provisional, reason_code=issues[0].code)
    effect.cover = day_cover(pay)
    effect.decisions = [decision]
    effect.issues = issues
    return effect
