"""Handler of the daily rests of the first year of a child of a public employee.

The rests "sono considerati ore lavorative agli effetti della durata e della
retribuzione del lavoro" (D.Lgs. 151/2001 art. 39 c. 2).  The indemnity of art.
43 is of the insurer; the pay of a public administration takes its place (art.
2 c. 2), and INPS circ. 81/2015 par. 1.1 does not list the rests among the
leaves of its employees with figurative contributions: the hours are ordinary
pay with every contribution.  The law sets it, whatever the agreement.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.handlers import _span
from italian_payroll_engine.absence.insured.hours.rules import hours_pay
from italian_payroll_engine.absence.insured.issue.rules import no_quota
from italian_payroll_engine.absence.insured.public.rules import PublicPay
from italian_payroll_engine.absence.insured.public.services import (
    post_public_leave,
    unpriced,
)
from italian_payroll_engine.absence.insured.rest.handlers import RESTS, RESTS_UNDERIVED
from italian_payroll_engine.decision.models import CalculationIssue

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.public.rules import PublicPayer
    from italian_payroll_engine.absence.insured.rest.inputs import NursingRestEvent
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx

__all__ = ["handle_public_rest"]


def handle_public_rest(
    event: NursingRestEvent,
    ctx: _EventHandlerCtx,
    terms: InsuredTerms,
    _payer: PublicPayer,
) -> EventEffect:
    """Pay the hours of rest in the month as hours of work.

    Returns:
        The effect of the rests; no item and a notice where the hourly pay
        cannot be derived, which hours paid whole do not need.
    """
    span = _span(event, terms, RESTS)
    if terms.pay is None:
        return no_quota(RESTS)
    hours = event.hours_within(*span)
    pay = hours_pay(event.hours, span, ctx.hourly, RESTS, RESTS_UNDERIVED, whole=True)
    issues: list[CalculationIssue] = []
    no_price = Decimal(0)
    if isinstance(pay, CalculationIssue):
        issues = unpriced(pay, Decimal(1), hours)
        no_price, pay = hours, Decimal(0)
    days = Decimal(sum(span[0] <= item.day <= span[1] for item in event.hours))
    source = terms.rates.nursing_rest.provenance.location
    effect = post_public_leave(
        RESTS,
        PublicPay(hours, pay, pay, days, unpriced=no_price, unpriced_whole=True),
        span,
        source,
        terms,
        ctx,
        path="insured_absence",
    )
    effect.issues += issues
    return effect
