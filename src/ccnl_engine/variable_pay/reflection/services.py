"""The variable elements that institutes paid on a full month's pay hold.

Half of the diaria fissa of an operatore di vendita
(:mod:`~ccnl_engine.variable_pay.travel.agreed.services`) and the average
commissions of a worker paid by them
(:mod:`~ccnl_engine.variable_pay.commission.rules`) are not in the pay chain of
a month: each institute adds them on its own window.  The tredicesima of a CCNL may
hold the average shift premiums of its year too
(:mod:`~ccnl_engine.variable_pay.shift_premium.rules`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.variable_pay.commission.rules import (
    extra_month_commission,
    leave_commission,
    monthly_commission,
    with_commission,
)
from ccnl_engine.variable_pay.commission.window.rules import Window
from ccnl_engine.variable_pay.shift_premium.rules import (
    thirteenth_shift_average,
    with_shift_average,
)
from ccnl_engine.variable_pay.travel.agreed import services as diaria

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest
    from ccnl_engine.run.models import RunKind

__all__ = ["absence_pay", "run_commission", "run_month_pay", "run_pay_share"]


def run_month_pay(
    chain: MonthlyPayChain, ccnl: CCNL, request: PeriodCalculationRequest, kind: RunKind
) -> MonthlyPayChain:
    """Return the chain of the run with the variable elements of an extra month.

    Returns:
        ``chain`` itself on a regular month, which pays the elements as such.
    """
    paid = diaria.run_month_pay(chain, ccnl, request, kind)
    paid = with_shift_average(paid, thirteenth_shift_average(ccnl, request, kind.value))
    return with_commission(paid, extra_month_commission(ccnl, request, kind.value))


def absence_pay(
    chain: MonthlyPayChain,
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    competence: date,
) -> MonthlyPayChain:
    """Return the chain of a month with the elements of its paid days off.

    Returns:
        ``chain`` with the diaria share and the commissions of the ferie and
        paid permits.
    """
    paid = diaria.absence_pay(chain, ccnl, request, competence)
    return with_commission(paid, leave_commission(ccnl, request, competence))


def run_commission(ctx: RunContext, window: Window = Window.OTHER) -> Decimal:
    """Return the monthly commissions an institute of the run pays.

    Returns:
        The stated average of ``window``, zero without one.
    """
    return monthly_commission(ctx.contract.ccnl, ctx.request, window)


def run_pay_share(ctx: RunContext, window: Window = Window.OTHER) -> Decimal:
    """Return the monthly variable elements an institute of the run pays.

    Returns:
        The diaria share and the average commissions of ``window``.
    """
    return diaria.run_pay_share(ctx) + run_commission(ctx, window)
