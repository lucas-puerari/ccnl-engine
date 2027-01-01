"""The service lodging in a run: its fringe benefit and its notices.

The elements of the lodging the month keeps are chosen by
:mod:`~italian_payroll_engine.employment.lodging.services`.  A regular run adds the
fringe benefit of the lodging
(:attr:`~italian_payroll_engine.employment.lodging.inputs.ServiceLodging.monthly_fringe`)
as a :class:`~italian_payroll_engine.variable_pay.inputs.FringeEvent`, so it goes
through the threshold of art. 51 c. 3 TUIR into the tax and the INPS base;
without the rendita or the expenses it adds nothing and a notice says so.
"""

from __future__ import annotations

import calendar
from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.lodging.inputs import LodgingHeating
from italian_payroll_engine.employment.lodging.services import lodged_share
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.variable_pay.inputs import FringeEvent

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.employment.lodging.inputs import ServiceLodging
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "LODGING_FACT",
    "LODGING_UNSTATED",
    "lodging_fringe",
    "lodging_issues",
]

#: Public fact that states the service lodging.
LODGING_FACT = "service_lodging"
#: Notice of a lodging whose fringe benefit is not computed.
LODGING_UNSTATED = "service_lodging_fringe_unstated"
#: Notice of an unheated lodging whose heating months are not stated.
HEATING_MONTHS_UNSTATED = "service_lodging_heating_months_unstated"
#: Notice of an autonomous heating whose refund is not stated.
REFUND_UNSTATED = "service_lodging_heating_refund_unstated"
#: Notice of a non-resident substitute whose energy value is not stated.
ENERGY_UNSTATED = "service_lodging_energy_substitute_unstated"


def _housed(chain: MonthlyPayChain) -> bool:
    """Return whether the chain provides a service lodging in kind.

    Returns:
        ``True`` when a ``housing`` lodging value is in the chain.
    """
    return any(a.lodging == "housing" for a, _ in chain.allowances)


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
        to the days of the month employed in the lodging; unchanged for another run, a
        level without a lodging or a lodging whose value is not known.
    """
    lodging = request.service_lodging
    if kind != "regular" or lodging is None or not _housed(chain):
        return request
    monthly = lodging.monthly_fringe
    if monthly is None:
        return request
    year, month = request.period_id.year, request.period_id.month
    employment = request.employment_period
    share = _month_share(employment, year, month) * lodged_share(
        lodging, date(year, month, 1), employment
    )
    event = FringeEvent(event_date=date(year, month, 1), amount=money(monthly * share))
    return replace(request, events=(*request.events, event))


def _fringe_issue(lodging: ServiceLodging | None) -> CalculationIssue | None:
    """Return the notice of a lodging whose fringe benefit is not known.

    Returns:
        The notice, ``None`` when the rendita and the expenses are stated.
    """
    if lodging is not None and lodging.monthly_fringe is not None:
        return None
    heating = (
        "the heating is taken as central (art. 119 c. 1 lett. g); "
        if lodging is None
        else ""
    )
    return _notice(
        LODGING_UNSTATED,
        "the service lodging is a fringe benefit of art. 51 c. 4 lett. c TUIR "
        "(30% of the rendita catastale plus the employer's expenses less the "
        f"rent); {heating}its rendita or expenses are not stated, so the tax "
        "and INPS bases leave it out",
    )


def _amount_issues(lodging: ServiceLodging) -> tuple[CalculationIssue, ...]:
    """Return the notices of the amounts the stated lodging needs and lacks.

    Returns:
        A notice for the heating months of an unheated lodging or of a
        non-resident substitute, the refund of an autonomous heating and
        the value of 40 kWh of a non-resident substitute, when not stated.
    """
    resident = lodging.non_resident_rooms is None
    missing = (
        (
            (lodging.heating is LodgingHeating.SUBSTITUTE or not resident)
            and lodging.heating_months is None,
            HEATING_MONTHS_UNSTATED,
            (
                "the heating substitute of EUR 33.96 (art. 119 c. 2) is paid in the "
                "months of the heating period, which are not stated (heating_months)"
            ),
        ),
        (
            lodging.heating is LodgingHeating.AUTONOMOUS
            and lodging.autonomous_heating_refund is None,
            REFUND_UNSTATED,
            (
                "the refund of the autonomous heating (art. 119 c. 3) is not stated "
                "(autonomous_heating_refund)"
            ),
        ),
        (
            not resident and lodging.energy_substitute is None,
            ENERGY_UNSTATED,
            (
                "the value of 40 kWh of a non-resident substitute (art. 27 c. 5) is "
                "not stated (energy_substitute)"
            ),
        ),
    )
    return tuple(_notice(code, text) for unstated, code, text in missing if unstated)


def _notice(code: str, text: str) -> CalculationIssue:
    """Return a provisional notice naming the service lodging.

    Returns:
        The notice: the amounts shown leave the element out.
    """
    return CalculationIssue(
        code=code,
        capability="fringe_benefit" if code == LODGING_UNSTATED else "base_salary",
        message=f"{text}: state Employment.service_lodging",
        status=CalculationStatus.PROVISIONAL,
        fact=LODGING_FACT,
        blocks=False,
    )


def lodging_issues(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Name the service lodging facts a regular run needs and lacks.

    Returns:
        Provisional notices that do not block the payment, for a regular run
        of a level with a service lodging; none otherwise.
    """
    level = ctx.contract.level
    lodged = any(a.lodging for a in level.fixed_allowances)
    if ctx.payment.run_id.kind != "regular" or not lodged:
        return ()
    lodging = ctx.request.service_lodging
    fringe = _fringe_issue(lodging) if _housed(ctx.regular_chain) else None
    amounts = () if lodging is None else _amount_issues(lodging)
    return (*((fringe,) if fringe else ()), *amounts)
