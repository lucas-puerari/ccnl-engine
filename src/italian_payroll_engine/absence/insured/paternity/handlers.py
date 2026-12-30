"""Handler of a compulsory paternity leave: deduction and INPS indemnity.

The run deducts the days of leave of its month at the CCNL daily quota and
pays back the INPS indemnity, 100% of the pay of the month before the leave
(art. 29 D.Lgs. 151/2001), advanced by the employer like the maternity
indemnity and posted as ``maternity_item``: outside the INPS and TFR bases.
A CCNL holiday target can still exceed the INPS daily base.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.base.rules import leave_base
from italian_payroll_engine.absence.insured.days.rules import deducted_days
from italian_payroll_engine.absence.insured.handlers import (
    _INTEGRATION,
    _decision,
    _span,
)
from italian_payroll_engine.absence.insured.issue.rules import no_quota
from italian_payroll_engine.absence.insured.paternity.rules import (
    employer_split,
    paternity_pay,
)
from italian_payroll_engine.absence.insured.posting.services import post_lines
from italian_payroll_engine.absence.payer.rules import day_cover
from italian_payroll_engine.variable_pay.reflection.policies import suspension_tfr

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.inputs import PaternityLeaveEvent
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx

__all__ = [
    "PATERNITY",
    "PATERNITY_BASE_LIMITATION",
    "PATERNITY_BASE_UNKNOWN",
    "_handle_paternity_leave",
]

#: Capability of a compulsory paternity leave.
PATERNITY = "paternity_leave"
#: INPS pays a paternity indemnity and the leave states no base.
PATERNITY_BASE_UNKNOWN = "paternity_base_pay_unknown"
#: Paternity paid on the pay of the run: the base of art. 23 is not computed.
PATERNITY_BASE_LIMITATION = "paternity_daily_base"


def _handle_paternity_leave(
    event: PaternityLeaveEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the days of the paternity leave in the month of the run.

    Returns:
        The items, entries, base deltas, decision and issues of the leave.
    """
    terms = ctx.insured
    span = _span(event, terms, PATERNITY)
    if terms is None or terms.pay is None:
        return no_quota(PATERNITY)
    base = leave_base(
        event.paternity_base_pay,
        terms,
        event.started_on,
        capability=PATERNITY,
        field="PaternityLeaveEvent.paternity_base_pay",
        code=PATERNITY_BASE_UNKNOWN,
        limitation=PATERNITY_BASE_LIMITATION,
    )
    days, employer_days = employer_split(
        event, None if terms.rules is None else terms.rules.paternity, span
    )
    maternity = None if terms.rules is None else terms.rules.maternity
    holiday = None if maternity is None else maternity.paternity_holiday
    pay = paternity_pay(
        days,
        terms.pay,
        terms.rates.paternity,
        base.rmgg,
        holiday,
        (
            holiday.holidays(
                *span,
                None if terms.employer is None else terms.employer.patron_saint_day,
            )
            if holiday is not None
            else frozenset()
        ),
    )
    own_units, own = deducted_days(terms.pay, employer_days)
    deduction = terms.pay.bounded(pay.deduction + own)
    if employer_days:
        own = max(Decimal(0), deduction - pay.deduction)
    pay = replace(pay, deduction=deduction - own)
    effect = post_lines(
        (
            ("abs", -pay.deduction, _INTEGRATION, pay.units),
            ("inps", terms.advance(pay.indemnity), "maternity_item", Decimal(pay.days)),
            ("intg", pay.integration, _INTEGRATION, Decimal(pay.days)),
            ("ownabs", -own, _INTEGRATION, own_units),
            ("own", own, _INTEGRATION, Decimal(len(employer_days))),
        ),
        ctx,
    )
    effect.decisions = [
        _decision(
            PATERNITY, terms, span, pay, modelled=True, advanced=terms.inps_advanced
        )
    ]
    effect.issues = [*base.issues, *terms.payer(PATERNITY)]
    effect.cover = day_cover(pay)
    effect.limitations = base.limitations
    effect.tfr_delta += suspension_tfr(
        terms, pay.units + own_units, (*days, *employer_days)
    )
    return effect
