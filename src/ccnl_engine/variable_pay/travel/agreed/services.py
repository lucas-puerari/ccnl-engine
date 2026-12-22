"""The pay share of an agreed diaria on the ferie and at the termination.

Commercio art. 164 pays the ferie "la retribuzione di fatto", which holds half
of the diaria fissa of an operatore di vendita (protocol art. 11), and a day
of it is a 26th of the month (art. 162, chiarimento a verbale): the divisor
the CCNL sets for the residual ferie.  The days of ferie carry no diaria, so
the half of its monthly average is paid on top of the monthly pay.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.leave.inputs import ferie_days_taken
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.run.models import RunKind
from ccnl_engine.variable_pay.travel.agreed.rules import (
    monthly_pay_share,
    with_diaria_pay,
)

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "ferie_pay",
    "month_pay",
    "request_pay_share",
    "run_month_pay",
    "run_pay_share",
]


def request_pay_share(ccnl: CCNL, request: PeriodCalculationRequest) -> Decimal:
    """Return the monthly pay share of the diaria average of the request.

    Returns:
        The share of the stated average, unrounded; zero without one.
    """
    return monthly_pay_share(ccnl, request.level_code, request.agreed_diaria_average)


def month_pay(
    chain: MonthlyPayChain, ccnl: CCNL, request: PeriodCalculationRequest
) -> MonthlyPayChain:
    """Return the chain of an extra month with the pay share of the diaria.

    Returns:
        ``chain`` paying the monthly share, of which the run pays the
        twelfths of the other elements.
    """
    return with_diaria_pay(chain, money(request_pay_share(ccnl, request)))


def run_month_pay(
    chain: MonthlyPayChain, ccnl: CCNL, request: PeriodCalculationRequest, kind: RunKind
) -> MonthlyPayChain:
    """Return the chain of the run with the pay share of the diaria.

    Returns:
        :func:`month_pay` on a tredicesima or quattordicesima, else ``chain``:
        a regular month pays the diaria itself.
    """
    if kind not in {RunKind.THIRTEENTH, RunKind.FOURTEENTH}:
        return chain
    return month_pay(chain, ccnl, request)


def ferie_pay(
    chain: MonthlyPayChain, ccnl: CCNL, request: PeriodCalculationRequest
) -> MonthlyPayChain:
    """Return the chain of a month with the pay share of the ferie taken.

    Returns:
        ``chain`` paying the monthly share over the ferie divisor of the
        CCNL for each day taken, rounded once; ``chain`` itself without a
        divisor.
    """
    work = ccnl.work_rules
    leave = None if work is None else work.leave_rules
    basis = None if leave is None else leave.termination
    divisor = None if basis is None else basis.ferie_divisor
    if divisor is None:
        return chain
    monthly = request_pay_share(ccnl, request)
    return with_diaria_pay(
        chain, money(ferie_days_taken(request.events) * monthly / divisor)
    )


def run_pay_share(ctx: RunContext) -> Decimal:
    """Return the monthly pay share of the diaria the indemnities read.

    Returns:
        The share of the stated average, zero without one.
    """
    return request_pay_share(ctx.contract.ccnl, ctx.request)
