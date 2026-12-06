"""The service lodging in a run: its heating value and its fringe benefit.

The level of a porter with a service lodging carries the conventional TFR
values of the lodging (``Allowance.lodging``, Portieri art. 134 c. 3).  The
heating value stays only while a central system heats the lodging: an
unheated lodging is paid the indennità sostitutiva instead, which the TFR
counts in its place (c. 4), and an autonomous system is refunded (art. 119
c. 3).  A regular run adds the fringe benefit of the lodging
(:attr:`~ccnl_engine.employment.lodging.inputs.ServiceLodging.monthly_fringe`)
as a :class:`~ccnl_engine.variable_pay.inputs.FringeEvent`, so it goes
through the threshold of art. 51 c. 3 TUIR into the tax and the INPS base;
without the rendita or the expenses it adds nothing and a notice says so.
"""

from __future__ import annotations

import calendar
from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.employment.lodging.inputs import LodgingHeating
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.variable_pay.inputs import FringeEvent

if TYPE_CHECKING:
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.employment.lodging.inputs import ServiceLodging
    from ccnl_engine.employment.period.inputs import EmploymentPeriod
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "LODGING_FACT",
    "LODGING_UNSTATED",
    "lodging_fringe",
    "lodging_issue",
    "with_heating",
]

#: Public fact that states the service lodging.
LODGING_FACT = "service_lodging"
#: Notice of a lodging whose fringe benefit is not computed.
LODGING_UNSTATED = "service_lodging_fringe_unstated"


def _housed(chain: MonthlyPayChain) -> bool:
    """Return whether the chain provides a service lodging in kind.

    Returns:
        ``True`` when a ``housing`` lodging value is in the chain.
    """
    return any(a.lodging == "housing" for a, _ in chain.allowances)


def with_heating(
    chain: MonthlyPayChain, lodging: ServiceLodging | None
) -> MonthlyPayChain:
    """Drop the conventional heating value of a lodging not centrally heated.

    Returns:
        ``chain`` without its ``heating`` lodging value when the stated
        lodging is heated otherwise; unchanged when it is central or not
        stated (the notice of :func:`lodging_issue` names the default).
    """
    if lodging is None or lodging.heating is LodgingHeating.CENTRAL:
        return chain
    kept = tuple((a, v) for a, v in chain.allowances if a.lodging != "heating")
    return replace(chain, allowances=kept)


def _month_share(period: EmploymentPeriod | None, year: int, month: int) -> Decimal:
    """Return the calendar share of the month the employment covers.

    Returns:
        The days employed in the month over its days, from 0 to 1.
    """
    days = calendar.monthrange(year, month)[1]
    first, last = date(year, month, 1), date(year, month, days)
    if period is not None:
        first = max(first, period.started_on)
        last = min(last, period.ended_on or last)
    return Decimal(max((last - first).days + 1, 0)) / Decimal(days)


def lodging_fringe(
    request: PeriodCalculationRequest, chain: MonthlyPayChain, kind: str
) -> PeriodCalculationRequest:
    """Add the fringe benefit of the service lodging to a regular run.

    Returns:
        The request with a fringe event of the month's value, in proportion
        to the days of the month employed; unchanged for another run, a
        level without a lodging or a lodging whose value is not known.
    """
    lodging = request.service_lodging
    if kind != "regular" or lodging is None or not _housed(chain):
        return request
    monthly = lodging.monthly_fringe
    if monthly is None:
        return request
    year, month = request.period_id.year, request.period_id.month
    share = _month_share(request.employment_period, year, month)
    event = FringeEvent(event_date=date(year, month, 1), amount=money(monthly * share))
    return replace(request, events=(*request.events, event))


def lodging_issue(ctx: RunContext) -> CalculationIssue | None:
    """Name the service lodging facts a regular run needs and lacks.

    Returns:
        A provisional notice that does not block the payment when the level
        provides a lodging and the rendita or the expenses are not stated;
        ``None`` otherwise.
    """
    lodging = ctx.request.service_lodging
    if (
        ctx.payment.run_id.kind != "regular"
        or not _housed(ctx.regular_chain)
        or (lodging is not None and lodging.monthly_fringe is not None)
    ):
        return None
    heating = (
        "the heating is taken as central (art. 119 c. 1 lett. g); "
        if lodging is None
        else ""
    )
    return CalculationIssue(
        code=LODGING_UNSTATED,
        capability="fringe_benefit",
        message=(
            "the service lodging is a fringe benefit of art. 51 c. 4 lett. c "
            "TUIR (30% of the rendita catastale plus the employer's expenses "
            f"less the rent); {heating}its rendita or expenses are not stated, "
            "so the tax and INPS bases leave it out: state "
            "Employment.service_lodging"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=LODGING_FACT,
        blocks=False,
    )
