"""Handler of the extraordinary leave of a public employee.

Dipartimento della funzione pubblica circ. 1/2012 par. 3 d: the indemnity "è
corrisposta nella misura dell'ultima retribuzione percepita e cioè quella
dell'ultimo mese di lavoro che precede il congedo", within the yearly ceiling
of art. 42 c. 5-ter D.Lgs. 151/2001, which holds the contributions of the
administration.  The law sets it, whatever the agreement: no clause is asked.
The pension contributions are due on what is paid, none for the TFS and TFR,
and the leave accrues no tredicesima (c. 5-quinquies).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.extraordinary.handlers import (
    CEILING_UNKNOWN,
    EXTRAORDINARY,
    LAST_PAY_UNKNOWN,
    _issue,
)
from italian_payroll_engine.absence.insured.handlers import _span
from italian_payroll_engine.absence.insured.issue.rules import no_quota
from italian_payroll_engine.absence.insured.public.rules import (
    PublicPay,
    extraordinary_share,
)
from italian_payroll_engine.absence.insured.public.services import post_public_leave
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.extraordinary.inputs import (
        ExtraordinaryLeaveEvent,
    )
    from italian_payroll_engine.absence.insured.public.rules import PublicPayer
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx

__all__ = ["handle_public_extraordinary"]


def handle_public_extraordinary(
    event: ExtraordinaryLeaveEvent,
    ctx: _EventHandlerCtx,
    terms: InsuredTerms,
    payer: PublicPayer,
) -> EventEffect:
    """Pay the days of the extraordinary leave in the month.

    Returns:
        The effect of the leave, with an issue for a last pay not stated and
        for a year without a published ceiling.
    """
    span = _span(event, terms, EXTRAORDINARY)
    if terms.pay is None:
        return no_quota(EXTRAORDINARY)
    issues: list[CalculationIssue] = []
    last_pay = event.last_fixed_pay
    if last_pay is None:
        last_pay = terms.pay.monthly
        issues.append(
            _issue(
                LAST_PAY_UNKNOWN,
                "the administration pays the extraordinary leave on the last pay "
                "of fixed and continuous items (ExtraordinaryLeaveEvent."
                "last_fixed_pay), which the leave does not state; the pay of the "
                "run is taken meanwhile",
                "last_fixed_pay",
            )
        )
    rates = terms.rates.extraordinary_leave
    year = span[0].year
    share, capped = extraordinary_share(last_pay, terms.pay, payer, rates, year)
    if not capped:
        issues.append(
            _issue(
                CEILING_UNKNOWN,
                f"the bundle holds no yearly ceiling of the leave for {year}: the "
                "days are paid uncapped",
            )
        )
    units, deduction = terms.pay.taken(*span)
    pay = PublicPay(
        units,
        deduction,
        money(deduction * share),
        Decimal((span[1] - span[0]).days + 1),
        outside_tfs=deduction,
    )
    source = rates.provenance.location
    effect = post_public_leave(
        EXTRAORDINARY, pay, span, source, terms, ctx, path="insured_absence"
    )
    effect.issues += issues
    return effect
