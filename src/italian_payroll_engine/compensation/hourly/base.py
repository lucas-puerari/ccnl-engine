"""Hourly percentage bases assembled from the paid monthly chain."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.inputs import FixedTerm
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.working_time.event_kinds import PREMIUM_ONLY
from italian_payroll_engine.working_time.inputs import OvertimeEvent

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable
    from datetime import date

    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.hourly.models import HourlyPercentage
    from italian_payroll_engine.compensation.models import Allowance
    from italian_payroll_engine.period.context.services import RunContext


def eligible(percentage: HourlyPercentage, allowance: Allowance) -> bool:
    """Return whether ``allowance`` enters the base of ``percentage``.

    Returns:
        ``True`` for an allowance included by name or by classification,
        unless the clause explicitly excludes it.
    """
    return allowance.code not in percentage.excluded and (
        allowance.code in percentage.base_allowances
        or percentage.code in allowance.hourly_percentage_bases
        or (percentage.include_individual and allowance.individual)
        or (percentage.include_territorial and allowance.territorial)
        or (percentage.include_company and allowance.company)
    )


def percentage_base(chain: MonthlyPayChain, percentage: HourlyPercentage) -> Decimal:
    """Return contractual base salary and the eligible paid elements.

    The named contractual allowances and, when the clause requests them,
    individual, territorial and company elements enter the percentage base.  An
    ordinary-remuneration floor integration is not automatically a named
    contractual allowance.

    Returns:
        The base of ``percentage`` on the pay of ``chain``; the whole cash
        pay for one of ``whole_pay``.
    """
    if percentage.whole_pay:
        return chain.base + chain.seniority + chain.absence_total
    return chain.base + sum(
        (
            value
            for allowance, value in chain.allowances
            if eligible(percentage, allowance)
        ),
        Decimal(0),
    )


def hourly_elements(
    chain: MonthlyPayChain, day: date, eligible: Callable[[Allowance], bool]
) -> Decimal:
    """Return the elements of ``chain`` paid by the hour that are eligible.

    An element paid by the hour (a provincial indennità territoriale di
    settore) is no part of the monthly pay of a full-time chain: its rate on
    ``day`` is added to the hourly base instead.

    Returns:
        The sum of the hourly rates of the eligible elements on ``day``.
    """
    return sum(
        (
            allowance.hourly.value_at(day)
            for allowance, _ in chain.allowances
            if allowance.hourly is not None and eligible(allowance)
        ),
        Decimal(0),
    )


def percentage_hourly_base(
    chain: MonthlyPayChain, percentage: HourlyPercentage, divisor: Decimal, day: date
) -> Decimal:
    """Return the hourly base of ``percentage`` on a full-time ``chain``.

    Returns:
        The monthly base over ``divisor`` plus the eligible hourly elements.
    """
    return percentage_base(chain, percentage) / divisor + hourly_elements(
        chain, day, lambda allowance: eligible(percentage, allowance)
    )


def hour_pay(
    chain: MonthlyPayChain,
    percentages: tuple[HourlyPercentage, ...],
    divisor: Decimal,
    day: date,
    *,
    in_tfr: bool = False,
) -> Decimal:
    """Return the pay of an hour of work, not rounded.

    Args:
        chain: Full-time pay chain of the worker.
        percentages: The percentages of the CCNL due on his hours.
        divisor: Hours the monthly pay is of.
        day: Competence day.
        in_tfr: Whether to count only what enters the TFR base.

    Returns:
        The cash elements over ``divisor``, those quoted by the hour and the
        percentages.
    """

    def counted(allowance: Allowance) -> bool:
        return not allowance.in_kind and (allowance.tfr_relevant or not in_tfr)

    monthly = sum((v for a, v in chain.allowances if counted(a)), Decimal(0))
    pay = (chain.base + chain.seniority + monthly) / divisor
    pay += hourly_elements(chain, day, counted)
    for percentage in percentages:
        if percentage.tfr_relevant or not in_tfr:
            base = percentage_hourly_base(chain, percentage, divisor, day)
            pay += base * percentage.rate.value_at(day)
    return pay


def percentage_due(
    percentage: HourlyPercentage,
    contract_type: object,
    day: date,
    roles: frozenset[str] | None,
) -> bool:
    """Return whether the run pays ``percentage`` on its hours.

    A percentage whose first period starts after ``day``, or whose rate on
    ``day`` is zero (a clause the CCNL introduces from a later day, Operai
    agricoli art. 54-bis from 1 January 2027), is not yet in force.  One
    of a ``role`` is paid to a worker whose ``roles`` hold it.  One gated
    by ``fixed_term_years`` is paid to a fixed-term worker with at least
    those consecutive qualifying years.

    Returns:
        ``True`` when the percentage is in force and its gates are met.

    Raises:
        MissingRequiredFactError: When a gated percentage is in force and
            the fixed-term worker states no ``qualifying_years``.
    """
    period = percentage.rate.period_at(day)
    if period is None or not period.value:
        return False
    if percentage.role is not None and percentage.role not in (roles or ()):
        return False
    needed = percentage.fixed_term_years
    if needed is None:
        return True
    if not isinstance(contract_type, FixedTerm):
        return False
    years = contract_type.qualifying_years
    if years is None:
        msg = (
            f"{percentage.code} is paid from {needed} consecutive qualifying "
            "years with the employer: FixedTerm.qualifying_years is not stated"
        )
        raise MissingRequiredFactError(msg, feature="base_salary")
    return years >= needed


def holidays_by_the_hour(ctx: RunContext) -> bool:
    """Return whether the run pays the worker's holidays as hours.

    A worker paid by the hour is paid each holiday, on a Sunday too, as the
    hours of the holiday treatment the run states
    (``PeriodFacts.paid_holiday_days``; Edilizia art. 17: "è dovuto anche nel
    caso in cui tali festività coincidano con il sabato o la domenica"):
    no further quota is due on top.  A worker paid by the service percentage
    is paid a day for each of them (Pubblici esercizi art. 132 cc. 2-3).

    Returns:
        Whether the run is paid by the hour and the CCNL sets the hours of a
        holiday (``hourly_pay.holiday_hours``), or by the service percentage.
    """
    basis = ctx.proration.hourly
    if basis is None or not basis.by_hours:
        return basis is not None
    spec = ctx.contract.ccnl.parameters.hourly_pay
    return spec is not None and spec.holiday_hours is not None


def overtime_worked_hours(events: Iterable[object]) -> Decimal:
    """Return the overtime hours of ``events`` worked beyond the paid hours.

    Returns:
        The hours of the overtime events but those of a kind already in the
        pay of the normal hours (``PREMIUM_ONLY``).
    """
    return sum(
        (
            e.hours
            for e in events
            if isinstance(e, OvertimeEvent) and e.kind not in PREMIUM_ONLY
        ),
        Decimal(0),
    )
