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
of the deduction (``absence_integration_item``: ordinary pay).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.base.rules import leave_base, run_daily_base
from ccnl_engine.absence.insured.days.rules import deducted_days
from ccnl_engine.absence.insured.handlers import _decision, _no_quota, _span
from ccnl_engine.absence.insured.hours.rules import hours_pay
from ccnl_engine.absence.insured.posting.services import post_lines
from ccnl_engine.absence.insured.rules import InsuredPay
from ccnl_engine.absence.insured.violence.inputs import FEATURE
from ccnl_engine.absence.insured.violence.rules import split_leave
from ccnl_engine.decision.models import CalculationIssue
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from ccnl_engine.absence.insured.rules import MonthPay
    from ccnl_engine.absence.insured.violence.inputs import GenderViolenceLeaveEvent
    from ccnl_engine.absence.insured.violence.rules import DayShare
    from ccnl_engine.event.handlers import EventEffect, _EventHandlerCtx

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


def _employer_pay(
    shares: tuple[DayShare, ...],
    event: GenderViolenceLeaveEvent,
    pay: MonthPay,
    ctx: _EventHandlerCtx,
    rate: Decimal,
) -> Decimal:
    """Return what the employer pays of its days, at its rate of the pay.

    Returns:
        The rate times the pay deducted for the employer's part of each
        day, rounded once; zero without such days.
    """
    hours = {item.day: item for item in event.hours}
    total = _ZERO
    for share in shares:
        if not share.employer:
            continue
        if share.hourly:
            day_pay = hours_pay(
                (hours[share.day],),
                (share.day, share.day),
                ctx.hourly,
                FEATURE,
                VIOLENCE_HOURS_UNDERIVED,
            )
            if isinstance(day_pay, CalculationIssue):
                continue
            total += day_pay * share.employer / share.leave
        else:
            total += deducted_days(pay, (share.day,))[1] * share.employer
    return money(total * rate)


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
        return _no_quota(FEATURE)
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
    units, deduction = deducted_days(terms.pay, whole)
    issues: list[CalculationIssue] = list(base.issues)
    hours = tuple(item for item in event.hours if span[0] <= item.day <= span[1])
    hourly = hours_pay(hours, span, ctx.hourly, FEATURE, VIOLENCE_HOURS_UNDERIVED)
    hour_units = sum((item.hours for item in hours), _ZERO)
    if isinstance(hourly, CalculationIssue):
        issues.append(hourly)
        hourly, hour_units = _ZERO, _ZERO
    inps_days = sum((s.inps for s in shares), _ZERO)
    indemnity = money(rates.indemnity_rate * daily * inps_days)
    own = (
        _ZERO
        if rules is None
        else _employer_pay(shares, event, terms.pay, ctx, rules.employer_rate)
    )
    effect = post_lines(
        (
            ("abs", -deduction, _INTEGRATION, units),
            ("habs", -hourly, _INTEGRATION, hour_units),
            ("inps", indemnity, "maternity_item", inps_days),
            ("own", own, _INTEGRATION, sum((s.employer for s in shares), _ZERO)),
        ),
        ctx,
    )
    pay = InsuredPay(
        units + hour_units, deduction + hourly, indemnity, len(shares), own
    )
    effect.decisions = [
        _decision(FEATURE, terms, span, pay, modelled=True, advanced=True)
    ]
    effect.issues = issues
    effect.limitations = base.limitations
    return effect
