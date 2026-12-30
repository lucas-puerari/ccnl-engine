"""Reduction of the gross of a public employee under the TFR at INPS.

DPCM 20 dicembre 1999 art. 1: under the TFR the 2.50% contribution of the
TFS is suppressed (c. 2) and "la retribuzione lorda viene ridotta in misura
pari al contributo previdenziale obbligatorio soppresso e contestualmente
viene stabilito un recupero in misura pari alla riduzione attraverso un
corrispondente incremento figurativo ai fini previdenziali e
dell'applicazione delle norme sul trattamento di fine rapporto" (c. 3).
The run posts the reduction as a negative earning (``public_tfr_reduction``,
policy ``it/deduction/public_tfr_reduction``): it lowers the gross, the
cost of the administration and the IRPEF taxable, and stays out of the
INPS and TFR bases, which keep the unreduced pay.

"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.fact.inputs import PublicEndOfService
from italian_payroll_engine.end_of_service.services import (
    end_of_service_base,
)
from italian_payroll_engine.extra_month.settlement.services import (
    ExtraMonthSettlement,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import PublicTfrReduction
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import (
    _make_entry,
    _require_resolution,
    _treatment_from_resolution,
)
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["public_tfr_reduction"]

_ZERO = Decimal(0)
_KIND = "public_tfr_reduction"
_EXTRA = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})


def public_tfr_reduction(ctx: RunContext, totals: _EventTotals) -> ExtraMonthSettlement:
    """Return the reduction of the gross the run posts, if any.

    INPS message 2968 of 27 July 2020 uses full virtual pay for reduced
    parental leave ("retribuzione “virtuale” intera"). Protected absences
    retain this base for contributions
    and the reduction, limited to available wages. A non-creditable absence
    removes its own pay; only the remaining TFR-only pay is excluded.

    Returns:
        A negative earning of 2.50% of the end-of-service base under the TFR
        at INPS; nothing otherwise.
    """
    regime = ctx.request.public_end_of_service
    inps = ctx.contract.year_rules.inps
    rates = None if inps is None else inps.end_of_service
    only = max(_ZERO, ctx.tfr_only_pay - totals.tfr_only_lost)
    pay = ctx.tfr_pay + totals.tfr_base - only
    extra = ctx.run_kind in _EXTRA
    base = end_of_service_base(rates, regime, pay, extra=extra)
    if rates is None or base is None or regime is not PublicEndOfService.TFR_INPS:
        return ExtraMonthSettlement()
    # Protected TFR pay may remain when the administration pays no wages.
    available = max(_ZERO, ctx.monthly_gross + totals.irpef_base)
    amount = -min(available, money(base * rates.tfs_employee_rate))
    if not amount:
        return ExtraMonthSettlement()
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.policy_context)
    treatment = _treatment_from_resolution(resolution)
    payment = ctx.contract.tctx.payment
    item_id = f"public_tfr_reduction_{ctx.run_id}"
    item = PublicTfrReduction(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=payment,
        quantity=Decimal(1),
        amount=amount,
        source="DPCM 20 dicembre 1999 art. 1 c. 3",
    )
    entry = _make_entry(
        item_id,
        item_id,
        _KIND,
        ctx.cp,
        payment,
        AccountKind.CASH_EARNINGS,
        amount,
        policy_id=resolution.policy_id,
    )
    return ExtraMonthSettlement(
        items=(item,),
        entries=(entry,),
        inps_base=amount if treatment.inps else _ZERO,
        tfr_base=amount if treatment.tfr else _ZERO,
        irpef_base=amount if treatment.irpef else _ZERO,
    )
