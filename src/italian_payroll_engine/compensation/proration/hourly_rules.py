"""Hourly divisor, hours and absent-hours guard for hour-based workers."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.capability.rule.services import Rule
    from italian_payroll_engine.compensation.hourly.models import HourlyPay
    from italian_payroll_engine.compensation.hourly.rate.models import HourlyRate
    from italian_payroll_engine.employment.fact.inputs import WeeklyHours
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def hourly_rule(ccnl: CCNL, name: str, day: date) -> tuple[Decimal | None, Rule]:
    """Return the hourly divisor in force on ``day`` and its rule.

    Returns:
        The divisor, ``None`` when the series has no value on ``day``.
    """
    period = ccnl.parameters.hourly_divisor.period_at(day)
    if period is None:
        return None, (f"{name}:hourly_divisor", None)
    rule: Rule = (f"{name}:hourly_divisor[{period.valid_from}]", period.provenance)
    return period.value, rule


def selected_hourly_rate(
    spec: HourlyPay, roles: frozenset[str] | None, level: str
) -> HourlyRate | None:
    """Select a rate only when its generic role and level were both stated.

    Returns:
        The matching row or ``None`` if the caller has not selected it.
    """
    return next(
        (
            rate
            for rate in spec.rates
            if roles and rate.role in roles and rate.level == level
        ),
        None,
    )


def paid_hourly_rate(
    rate: Decimal | None,
    request: PeriodCalculationRequest,
    spec: HourlyPay,
    name: str,
) -> tuple[Decimal | None, tuple[Rule, ...]]:
    """Return what an hour of a selected rate is paid, and the rule of its rise.

    Returns:
        ``rate`` with the hourly elements the caller states, raised in the
        sub-sectors of ``HourlyPay.subsector_rise``, with that rule;
        ``None`` for a worker without a selected rate.
    """
    if rate is None:
        return None, ()
    paid = rate + (request.hourly_pay_elements or Decimal(0))
    rise = spec.subsector_rise
    if rise is None or request.employer.subsector not in rise.subsectors:
        return paid, ()
    rule: Rule = (f"{name}:hourly_pay.subsector_rise", rise.provenance)
    return paid * (1 + rise.rate), (rule,)


def hourly_ratio(weekly: WeeklyHours | None, full: WeeklyHours | None) -> Decimal:
    """Return the part-time share used by the hourly divisor.

    Returns:
        Contracted weekly hours divided by full-time hours, or one.
    """
    if weekly is not None and full is not None and weekly.value < full.value:
        return weekly.value / full.value
    return Decimal(1)


def reject_deducted_absences(request: PeriodCalculationRequest, fact: str) -> None:
    """Reject an absence event of a worker whose pay already leaves it out.

    Args:
        request: The period request.
        fact: Public fact whose value holds the time worked alone.

    Raises:
        InvalidInputError: When the request carries an ``AbsenceEvent``: the
            absent time is not in ``fact``, so it would be deducted twice.
    """
    for i, event in enumerate(request.events):
        if isinstance(event, AbsenceEvent):
            msg = (
                "the CCNL pays the worker for the time worked: the absent "
                f"hours are already excluded from {fact}, an AbsenceEvent "
                "would deduct them a second time"
            )
            raise InvalidInputError(
                msg, field=f"PeriodFacts.events[{i}]", feature="base_salary"
            )


def paid_holiday_hours(
    request: PeriodCalculationRequest, spec: HourlyPay, ratio: Decimal, name: str
) -> tuple[Decimal | None, tuple[Rule, ...]]:
    """Return the paid hours of the stated holidays and their rule.

    Returns:
        The hours, ``None`` without stated holidays or a CCNL rule, and the
        rule of the holiday hours when both are known.
    """
    holidays = getattr(request, "paid_holiday_days", None)
    if holidays is None or spec.holiday_hours is None:
        return None, ()
    provenance = present(spec.holiday_provenance)
    full = request.full_time_weekly_hours
    week = None if full is None else full.value
    per_day = present(spec.holiday_hours_of(request.level_code, week))
    hours = Decimal(holidays.value) * per_day * ratio
    return hours, ((f"{name}:hourly_pay.holiday_hours", provenance),)


def service_hours(
    request: PeriodCalculationRequest, spec: HourlyPay | None, name: str
) -> tuple[Decimal | None, tuple[Rule, ...]]:
    """Return the hours a run paid by the hour pays, and the minimum's rule.

    A selected rate with a minimum per service pays each service of
    ``ContributableHours.services`` at least that minimum; without the
    services of a month with hours, the hours are unknown.

    Returns:
        The hours, ``None`` when unknown, and the rule of the minimum.
    """
    stated = request.ordinary_hours_worked
    minimum = None if spec is None else spec.minimum_service_hours
    if stated is None or minimum is None:
        return (None if stated is None else stated.value), ()
    spec = present(spec)
    rule: Rule = (
        f"{name}:hourly_pay.minimum_service_hours",
        spec.minimum_service_provenance,
    )
    if not stated.services:
        return (None if stated.value else stated.value), (rule,)
    return sum((max(h, minimum) for h in stated.services), Decimal(0)), (rule,)
