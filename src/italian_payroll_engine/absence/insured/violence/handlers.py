"""Handler of the leave of art. 24 D.Lgs. 80/2015: deduction and indemnity.

The run deducts the days of leave of its month at the CCNL daily quota, and
the hours of an hourly day at the CCNL hourly base, and pays back the INPS
indemnity: 100% of the daily base of the pay period before the leave, its
fixed and continuous items (art. 24 c. 4; art. 23 D.Lgs. 151/2001 by INPS
circ. 65/2016 par. 1), half of it for an hourly day.  The employer
advances it and offsets it against the INPS contributions, as the
maternity indemnity (``maternity_item``: outside the INPS and TFR bases,
the days covered by figurative contributions).  The deducted days keep the
TFR base, and the leave counts for the seniority, the ferie, the 13th and
the TFR (art. 24 c. 4): the days do not suspend the accruals.  The days a
CCNL adds after the statutory 90 are the employer's, paid back at its rate
of the deduction (``absence_integration_item``: ordinary pay); under
``no_accrual`` the TFR base loses them.  The pay share
of an agreed diaria is a line of its own, the employer's on every day; whole, it
enters the TFR base, as the fixed pay of the days that accrue does.

The daily base holds the daily share of the extra months of the CCNL, as
the maternity base of art. 23 c. 2 does, while the employer still pays the
13th and the 14th of the leave months in full, as art. 22 c. 3 has it for
maternity: circ. 65/2016 refers to art. 23 without leaving the share out,
and the engine reads it the worker's way (maintainer criteria of 6
December 2026).  A CCNL that limits the extra months of the leave would be
a rule of its own, as ``MaternityRules.extra_month_share``.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.base.rules import leave_base, run_daily_base
from italian_payroll_engine.absence.insured.days.rules import (
    deducted_days,
    month_of_leave,
    part_month_of_leave,
)
from italian_payroll_engine.absence.insured.handlers import _decision, _span
from italian_payroll_engine.absence.insured.hours.rules import hours_pay
from italian_payroll_engine.absence.insured.issue.rules import no_quota
from italian_payroll_engine.absence.insured.posting.services import post_lines
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.absence.insured.violence.inputs import FEATURE
from italian_payroll_engine.absence.insured.violence.rules import (
    accrued_profit,
    agreed_pay,
    clause_pay,
    split_leave,
)
from italian_payroll_engine.absence.payer.rules import day_cover
from italian_payroll_engine.compensation.hourly.absence.suspension.rules import (
    suspended_pay,
)
from italian_payroll_engine.decision.models import CalculationIssue
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import date

    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.absence.insured.violence.inputs import (
        GenderViolenceLeaveEvent,
    )
    from italian_payroll_engine.absence.insured.violence.models import (
        GenderViolenceRules,
    )
    from italian_payroll_engine.absence.insured.violence.rules import DayShare
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

    type _Days = Callable[[MonthPay, tuple[date, ...]], tuple[Decimal, Decimal]]

__all__ = [
    "VIOLENCE_BASE_LIMITATION",
    "VIOLENCE_BASE_UNKNOWN",
    "VIOLENCE_HOURS_UNDERIVED",
    "_handle_gender_violence_leave",
]

#: INPS pays the indemnity and the leave states no base.
VIOLENCE_BASE_UNKNOWN = "violence_base_pay_unknown"
#: The leave paid on the pay of the run: the base of art. 23 is not computed.
VIOLENCE_BASE_LIMITATION = "gender_violence_daily_base"
#: Hours of an hourly day whose CCNL hourly base the engine cannot derive.
VIOLENCE_HOURS_UNDERIVED = "gender_violence_hours_underived"
_INTEGRATION = "absence_integration_item"
_ZERO = Decimal(0)


def _measure(shares: tuple[DayShare, ...], rules: GenderViolenceRules | None) -> _Days:
    """Return how the whole days of the month are priced.

    Returns:
        :func:`month_of_leave` when the days are all of the months a CCNL adds,
        :func:`part_month_of_leave` when some are, else :func:`deducted_days`.
    """
    if rules is None or rules.employer_months is None:
        return deducted_days
    others = tuple(s.day for s in shares if s.employer != 1)
    return partial(part_month_of_leave, others=others) if others else month_of_leave


def _employer_pay(
    shares: tuple[DayShare, ...],
    event: GenderViolenceLeaveEvent,
    pay: MonthPay,
    measure: _Days,
    hourly: HourlyTerms | Decimal,
) -> Decimal:
    """Return the pay of the employer's days, before its rate.

    The days the employer pays whole are deducted together, as the run
    deducts them, so that at a rate of 1 the pay equals the deduction to the
    cent; only the day split with INPS, at most one, is priced alone.

    Args:
        shares: The days of leave of the month.
        event: The leave.
        pay: The pay the clause is of.
        measure: How the whole days are priced (:func:`_measure`).
        hourly: The hourly base of the run, or the pay of an hour of a clause
            of the minimo alone.

    Returns:
        The pay deducted for the employer's part of each day; zero without
        such days.
    """
    own = [s for s in shares if s.employer]
    whole = tuple(s.day for s in own if not s.hourly and s.employer == s.leave)
    total = measure(pay, whole)[1] if whole else _ZERO
    for share in own:
        if not share.hourly and share.employer != share.leave:
            total += deducted_days(pay, (share.day,))[1] * share.employer
    # INPS pays the "voci fisse e continuative" (art. 24 c. 4); the days a CCNL adds
    # are "retribuiti", no base named: on the ordinary pay, average piecework too.
    for share in own:
        total += pay.piecework.get(share.day, _ZERO) * share.employer / share.leave
    items = tuple(item for item in event.hours if item.day in {s.day for s in own})
    if items and isinstance(hourly, Decimal):
        total += sum((item.hours for item in items), _ZERO) * hourly
    elif items and not isinstance(hourly, Decimal):
        span = (items[0].day, items[-1].day)
        day_pay = hours_pay(items, span, hourly, FEATURE, VIOLENCE_HOURS_UNDERIVED)
        if not isinstance(day_pay, CalculationIssue):
            total += day_pay
    return total


def _clause_pay(
    shares: tuple[DayShare, ...],
    event: GenderViolenceLeaveEvent,
    pay: MonthPay,
    rules: GenderViolenceRules | None,
    hourly: HourlyTerms,
    monthly_hours: Decimal,
    *,
    adjustment: Decimal = _ZERO,
) -> Decimal:
    """Return what the employer pays of its days, at its rate of the pay.

    Returns:
        The amount, rounded once; zero without a clause.
    """
    if rules is None:
        return _ZERO
    base = clause_pay(pay, rules)
    hour = base.chain.base / monthly_hours if rules.of_minimum else hourly
    total = _employer_pay(shares, event, base, _measure(shares, rules), hour)
    if adjustment and not rules.of_minimum:
        closing_share = next(
            (s.employer for s in reversed(shares) if not s.hourly), _ZERO
        )
        total += adjustment * closing_share
    return money(max(_ZERO, total) * rules.employer_rate)


def _handle_gender_violence_leave(
    event: GenderViolenceLeaveEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the days of the leave in the month of the run.

    Returns:
        The items, entries, base deltas, decision and issues of the leave.
    """
    terms = ctx.insured
    span = _span(event, terms, FEATURE)
    if terms is None or terms.pay is None:
        return no_quota(FEATURE)
    rates = terms.rates.gender_violence
    rules = None if terms.rules is None else terms.rules.gender_violence
    shares = tuple(
        s for s in split_leave(event, rates.days, rules) if span[0] <= s.day <= span[1]
    )
    base = leave_base(
        event.violence_base_pay,
        terms,
        event.started_on,
        capability=FEATURE,
        field="GenderViolenceLeaveEvent.violence_base_pay",
        code=VIOLENCE_BASE_UNKNOWN,
        limitation=VIOLENCE_BASE_LIMITATION,
    )
    daily = base.rmgg
    if daily is None:
        daily = run_daily_base(terms.pay, rates.daily_divisor)
    whole = tuple(s.day for s in shares if not s.hourly)
    units, deduction = _measure(shares, rules)(terms.pay, whole)
    inps_days = sum((s.inps for s in shares), _ZERO)
    # Without a day of INPS the pay of the month before is not read.
    issues = [*(base.issues if inps_days else ()), *terms.payer(FEATURE)]
    hours = tuple(item for item in event.hours if span[0] <= item.day <= span[1])
    hourly = hours_pay(hours, span, ctx.hourly, FEATURE, VIOLENCE_HOURS_UNDERIVED)
    hour_units = sum((item.hours for item in hours), _ZERO)
    if isinstance(hourly, CalculationIssue):
        issues.append(hourly)
        hourly, hour_units = _ZERO, _ZERO
    indemnity = money(rates.indemnity_rate * daily * inps_days)
    rate = _ZERO if rules is None or rules.of_minimum else rules.employer_rate
    monthly_hours = terms.hourly_divisor * (terms.part_time or Decimal(1))
    own = _clause_pay(
        shares,
        event,
        terms.pay,
        rules,
        ctx.hourly,
        monthly_hours,
        adjustment=terms.pay.bounded(deduction) - deduction,
    )
    diaria = money(agreed_pay(shares, hours, terms.pay, monthly_hours, rate))
    effect = post_lines(
        (
            ("abs", -terms.pay.bounded(deduction), _INTEGRATION, units),
            ("habs", -hourly, _INTEGRATION, hour_units),
            ("inps", terms.advance(indemnity), "maternity_item", inps_days),
            ("own", own, _INTEGRATION, sum((s.employer for s in shares), _ZERO)),
            ("diaria", diaria, _INTEGRATION, sum((s.leave for s in shares), _ZERO)),
        ),
        ctx,
    )
    accrues = rules is None or not rules.no_accrual
    normal = replace(terms.pay, agreed_share=terms.pay.tfr_share)
    away = suspended_pay(terms.absence, whole, hour_units)
    effect.tfr_delta += away * accrues + money(
        agreed_pay(shares, hours, normal, monthly_hours, Decimal(accrues))
        + accrued_profit(shares, terms.pay.tfr_piecework, accrues=accrues)
    )
    if not accrues:
        fixed = replace(terms.pay, piecework={})
        lost = _employer_pay(shares, event, fixed, _measure(shares, rules), ctx.hourly)
        effect.tfr_delta -= money(money(lost) * (1 - terms.pay.outside_tfr))
    pay = InsuredPay(
        units + hour_units,
        terms.pay.bounded(deduction) + hourly,
        indemnity,
        len(shares),
        own + diaria,
    )
    effect.decisions = [
        _decision(
            FEATURE, terms, span, pay, modelled=True, advanced=terms.inps_advanced
        )
    ]
    effect.cover = day_cover(pay)
    effect.issues = issues
    effect.limitations = base.limitations if inps_days else ()
    return effect
