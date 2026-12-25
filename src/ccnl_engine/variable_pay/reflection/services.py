"""The variable elements that institutes paid on a full month's pay hold.

Half of the diaria fissa of an operatore di vendita
(:mod:`~ccnl_engine.variable_pay.travel.agreed.services`) and the average
commissions of a worker paid by them
(:mod:`~ccnl_engine.variable_pay.commission.rules`) are not in the pay chain of
a month: each institute adds them on its own window.  The normal pay of a CCNL may
hold the average premiums of the regular shifts too
(:mod:`~ccnl_engine.variable_pay.shift_premium.rules`).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.run.models import RunKind
from ccnl_engine.variable_pay.commission.rules import (
    extra_month_commission,
    leave_commission,
    monthly_commission,
    with_commission,
)
from ccnl_engine.variable_pay.commission.window.rules import Window
from ccnl_engine.variable_pay.shift_premium.rules import (
    absence_shift_tfr,
    monthly_shift_average,
    thirteenth_shift_average,
    with_shift_average,
)
from ccnl_engine.variable_pay.travel.agreed import services as diaria

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "absence_pay",
    "run_absence_tfr",
    "run_commission",
    "run_holiday_pay",
    "run_month_pay",
    "run_pay_share",
]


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


def _shift_average(ctx: RunContext) -> Decimal:
    return monthly_shift_average(ctx.contract.ccnl, ctx.request)


def run_absence_tfr(ctx: RunContext) -> Decimal:
    """Return what the TFR base of the run holds of the variable pay of absences.

    Returns:
        The average shift premiums of the days away; zero on a run that is not
        the regular one of the month.
    """
    if ctx.run_kind is not RunKind.REGULAR:
        return Decimal(0)
    competence = ctx.contract.tctx.competence
    return absence_shift_tfr(ctx.contract.ccnl, ctx.request, competence)


def run_holiday_pay(ctx: RunContext) -> Decimal:
    """Return the monthly variable elements a holiday on a Sunday pays.

    Returns:
        The average commissions and the average shift premiums.
    """
    return run_commission(ctx) + _shift_average(ctx)


def run_pay_share(ctx: RunContext, window: Window = Window.OTHER) -> Decimal:
    """Return the monthly variable elements an institute of the run pays.

    Returns:
        The diaria share, the average commissions of ``window`` and the average
        shift premiums.
    """
    commission = run_commission(ctx, window)
    return diaria.run_pay_share(ctx) + commission + _shift_average(ctx)
