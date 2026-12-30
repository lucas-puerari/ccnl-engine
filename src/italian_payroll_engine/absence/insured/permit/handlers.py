"""Handler of the permits to assist a disabled person: deduction and indemnity.

The run deducts the days of permit of its month at the CCNL daily quota and
pays them back in full as the INPS indemnity the employer advances (art. 43
D.Lgs. 151/2001), posted as ``maternity_item``: out of the INPS base, the
days covered by figurative contributions (art. 44 c. 2).  The deduction
keeps the TFR base, as payroll practice holds for these permits: the days
are paid and counted in the seniority (L. 104/1992 art. 33 c. 4, D.Lgs.
151/2001 artt. 43 and 34 c. 5), by the maintainer's decision of
2026-11-15 (the resolved engine limitation ``disability_permit_tfr``).

A medical permit and a marriage leave, which INPS pays in part, are of
:mod:`~italian_payroll_engine.absence.insured.permit.allowance.handlers`.

An hour of permit is paid as :mod:`~italian_payroll_engine.absence.insured.hours.rules`
says.  Where the engine cannot derive its base the hours post nothing: the
run records the ``incomplete`` issue
``disability_permit_hours_underived`` naming the reason, and the decision
of the permits is ``incomplete`` with the same reason.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.days.rules import deducted_days
from italian_payroll_engine.absence.insured.handlers import (
    _INTEGRATION,
    _decision,
    _span,
)
from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.absence.insured.hours.rules import hours_pay
from italian_payroll_engine.absence.insured.issue.rules import no_quota
from italian_payroll_engine.absence.insured.permit.allowance.handlers import (
    handle_marriage_leave,
    handle_medical_permit,
)
from italian_payroll_engine.absence.insured.permit.inputs import InsuredPermitKind
from italian_payroll_engine.absence.insured.posting.services import post_lines
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.absence.payer.rules import day_cover
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.absence.insured.permit.inputs import (
        DisabilityPermitEvent,
    )
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx

__all__ = [
    "HOURS_UNDERIVED",
    "PERMITS",
    "_handle_disability_permit",
]

#: Capability of the permits to assist a disabled person.
PERMITS = "disability_permits"
#: Hours of permit whose CCNL hourly base the engine cannot derive.
HOURS_UNDERIVED = "disability_permit_hours_underived"
_ZERO = Decimal(0)


def _in_hours(
    event: DisabilityPermitEvent, week: Mapping[int, Decimal]
) -> DisabilityPermitEvent:
    """Return the permits of a worker paid the hours of the calendar, in hours.

    The indemnity is "l'intero ammontare della retribuzione" (D.Lgs. 151/2001 art.
    43 c. 1): that of the hours the day has, not a share of the month.

    Returns:
        ``event`` with the hours of each whole day.

    Raises:
        InvalidInputError: When a whole day is one the worker does not work.
    """
    free = [day for day in event.days if day.weekday() not in week]
    if free:
        field = "DisabilityPermitEvent.days"
        msg = (
            f"{field}: the worker has no hours on {free[0]}; state the days of his "
            "week in Employment.full_time_week_days or work_pattern"
        )
        raise InvalidInputError(msg, field=field, feature=PERMITS)
    whole = tuple(LeaveHours(day, week[day.weekday()]) for day in event.days)
    hours = tuple(sorted((*event.hours, *whole), key=lambda item: item.day))
    return replace(event, days=(), hours=hours)


def _handle_disability_permit(
    event: DisabilityPermitEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the days and hours of permit in the month of the run.

    Returns:
        The items, entries, base deltas, decision, issues and limitation
        of the permits.
    """
    terms = ctx.insured
    span = _span(event, terms, PERMITS)
    if terms is None or terms.pay is None:
        return no_quota(PERMITS)
    if event.kind is InsuredPermitKind.MEDICAL:
        return handle_medical_permit(event, ctx, terms, terms.pay, span)
    if event.kind is InsuredPermitKind.MARRIAGE:
        return handle_marriage_leave(event, ctx, terms, terms.pay, span)
    if terms.week is not None:
        event = _in_hours(event, terms.week)
    days = event.days_within(*span)
    units, quota = deducted_days(terms.pay, days)
    deduction = terms.pay.bounded(quota)
    rate = terms.rates.disability_permit.indemnity_rate
    indemnity = money(rate * quota)
    hours = event.hours_within(*span)
    hour_pay = hours_pay(event.hours, span, ctx.hourly, PERMITS, HOURS_UNDERIVED)
    issues = []
    if isinstance(hour_pay, CalculationIssue):
        issues, hours, hour_pay = [hour_pay], _ZERO, _ZERO
    hour_indemnity = money(rate * hour_pay)
    pay = InsuredPay(units, deduction + hour_pay, indemnity + hour_indemnity, len(days))
    effect = post_lines(
        (
            ("abs", -deduction, _INTEGRATION, units),
            ("inps", indemnity, "maternity_item", Decimal(len(days))),
            ("abshours", -hour_pay, _INTEGRATION, hours),
            ("inpshours", hour_indemnity, "maternity_item", hours),
        ),
        ctx,
    )
    decision = _decision(PERMITS, terms, span, pay, modelled=True, advanced=True)
    if issues:
        incomplete = CalculationStatus.INCOMPLETE
        decision = replace(decision, status=incomplete, reason_code=HOURS_UNDERIVED)
    effect.cover = day_cover(pay)
    effect.decisions = [decision]
    effect.issues = issues
    return effect
