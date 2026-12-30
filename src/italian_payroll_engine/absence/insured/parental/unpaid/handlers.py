"""Posting of a parental leave the CCNL leaves without any pay.

The parental leave of D.Lgs. 151/2001 does not reach domestic work (art. 62):
the CCNL gives each parent up to four months "senza maturazione di alcun
istituto retributivo diretto e indiretto" (lavoro domestico art. 25 c. 7).
The run deducts the days as an unpaid absence and pays no indemnity; their
pay and their board and lodging leave the TFR base.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.handlers import _decision
from italian_payroll_engine.absence.insured.posting.services import post_lines
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.absence.payer.rules import day_cover
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx

__all__ = ["post_unpaid_leave"]


def _in_kind(pay: MonthPay, span: tuple[date, date], deduction: Decimal) -> Decimal:
    """Return the board and lodging the days of ``span`` do not mature.

    Returns:
        Their value for the units of the days, or for the share of the month
        the leave deducts when the other absences of the month settle it.
    """
    units, quota = pay.deducted(*span)
    if deduction != quota:
        return money(pay.chain.in_kind_total * deduction / pay.monthly)
    return pay.chain.prorated(units, pay.quota.divisor).in_kind_total


def post_unpaid_leave(
    capability: str,
    terms: InsuredTerms,
    pay: MonthPay,
    span: tuple[date, date],
    ctx: _EventHandlerCtx,
) -> EventEffect:
    """Post the deduction of the days of ``span`` alone.

    Returns:
        The deduction and the decision; the TFR delta takes off the value of
        board and lodging of the days too.
    """
    units, deduction = pay.taken(*span, equivalent=True)
    days = (span[1] - span[0]).days + 1
    effect = post_lines((("abs", -deduction, "absence_deduction", units),), ctx)
    effect.tfr_delta -= _in_kind(pay, span, deduction)
    paid = InsuredPay(units, deduction, Decimal(0), days)
    effect.cover = day_cover(paid)
    effect.decisions = [
        _decision(capability, terms, span, paid, modelled=True, advanced=False)
    ]
    return effect
