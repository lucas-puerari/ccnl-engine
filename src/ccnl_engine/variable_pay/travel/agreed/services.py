"""The pay share of an agreed diaria on the paid absences and at the termination.

Commercio art. 164 pays the ferie "la retribuzione di fatto", which holds half
of the diaria fissa of an operatore di vendita (protocol art. 11), and a day
of it is a 26th of the month (art. 162, chiarimento a verbale): the divisor
the CCNL sets for the residual ferie.  The permits taken (art. 161, paid at
their expiry "con la retribuzione di fatto"), the study permits (arts. 169, 174) and
the rest given back for an electoral duty (art. 170, days of work "a tutti gli
effetti") follow: an hour is a 168th (art. 215).  None of these days carries a
diaria, so the half of its monthly average is paid on top of the monthly pay.
The other paid days without a diaria, that no event states, are those of
``PeriodFacts.agreed_diaria_days``: the weekday holidays not spent
travelling, which art. 213 names with the permits, the union permits and
assemblies of protocol art. 23, the working days at a poll and the leaves of
arts. 171 and 173.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.polling_duty.inputs import PollingDutyEvent
from ccnl_engine.employment.full_time.rules import part_time_ratio
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.leave.inputs import LeaveTakenEvent
from ccnl_engine.leave.study.inputs import StudyPermitEvent
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.run.models import RunKind
from ccnl_engine.variable_pay.travel.agreed.rules import (
    clause_of,
    monthly_pay_share,
    with_diaria_pay,
)

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "absence_pay",
    "month_pay",
    "request_pay_share",
    "run_month_pay",
    "run_pay_share",
]

_ZERO = Decimal(0)
_ONE = Decimal(1)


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


def _days_off(events: Iterable[object]) -> Decimal:
    """Return the paid days without diaria of the events of a month.

    Returns:
        The days of ferie and of the permits counted in days, and the rests
        given back for an electoral duty.
    """
    days = _ZERO
    for event in events:
        if isinstance(event, LeaveTakenEvent) and event.bucket.unit == "days":
            days += event.quantity
        elif isinstance(event, PollingDutyEvent) and event.compensatory_rest:
            days += len(event.days)
    return days


def _hours_off(events: Iterable[object]) -> Decimal:
    """Return the paid hours without diaria of the events of a month.

    Returns:
        The hours of the permits taken and of the study permits.
    """
    hours = _ZERO
    for event in events:
        if isinstance(event, LeaveTakenEvent) and event.bucket.unit == "hours":
            hours += event.quantity
        elif isinstance(event, StudyPermitEvent):
            hours += event.hours
    return hours


def absence_pay(
    chain: MonthlyPayChain,
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    competence: date,
) -> MonthlyPayChain:
    """Return the chain of a month with the pay share of the paid absences.

    An hour is that of the residual permits: a part-time worker's monthly
    share is of the hours of the part time.

    Returns:
        ``chain`` paying the monthly share over the ferie divisor of the
        CCNL for each day and over its hourly divisor for each hour, rounded
        once; ``chain`` itself without a ferie divisor.

    Raises:
        InvalidInputError: When days without the diaria are stated and the
            level has no agreed diaria.
    """
    other = request.agreed_diaria_days or _ZERO
    if other and clause_of(ccnl, request.level_code) is None:
        msg = (
            f"level {request.level_code} of {ccnl.meta.ccnl_id} has no agreed "
            "diaria that is part of the pay"
        )
        raise InvalidInputError(
            msg, field="PeriodFacts.agreed_diaria_days", feature="travel_allowance"
        )
    work = ccnl.work_rules
    leave = None if work is None else work.leave_rules
    basis = None if leave is None else leave.termination
    divisor = None if basis is None else basis.ferie_divisor
    if divisor is None:
        return chain
    monthly = request_pay_share(ccnl, request)
    hourly = ccnl.parameters.hourly_divisor.value_at(competence)
    ratio = part_time_ratio(request) or _ONE
    pay = (_days_off(request.events) + other) * monthly / divisor
    pay += _hours_off(request.events) * monthly / (hourly * ratio)
    return with_diaria_pay(chain, money(pay))


def run_pay_share(ctx: RunContext) -> Decimal:
    """Return the monthly pay share of the diaria the indemnities read.

    Returns:
        The share of the stated average, zero without one.
    """
    return request_pay_share(ctx.contract.ccnl, ctx.request)
