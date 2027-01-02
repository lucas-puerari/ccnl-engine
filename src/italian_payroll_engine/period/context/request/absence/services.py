"""Limit an absence reported past the last employed day to the time owed."""

from __future__ import annotations

from dataclasses import replace
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.month.rules import month_method
from italian_payroll_engine.compensation.proration.month.rules import worker_week
from italian_payroll_engine.compensation.proration.rules import payable_days

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.models import DailyDivisorMethod
    from italian_payroll_engine.agreement.models import CCNL
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def _kept_units(units: Decimal, weights: tuple[Decimal, ...], kept: int) -> Decimal:
    """Allocate aggregate units to the employed prefix.

    Returns:
        Units weighted across dates, or shared evenly if no date has weight.
    """
    total = sum(weights, Decimal(0))
    return (
        units * sum(weights[:kept], Decimal(0)) / total
        if total
        else units * kept / len(weights)
    )


def _clip(
    event: WorkEvent,
    end: date,
    request: PeriodCalculationRequest,
    method: DailyDivisorMethod,
) -> WorkEvent | None:
    """Return the event with only its employed time, or none if no hours remain.

    Returns:
        Non-absence events and absences ending in employment unchanged. For a
        longer absence, spread aggregate days across contractual payable days
        and aggregate hours across scheduled hours (payable days if unstated).
        Round a fractional aggregate day to the nearest whole day.
    """
    if (
        not isinstance(event, AbsenceEvent)
        or event.end_date is None
        or event.end_date <= end
    ):
        return event
    dates = event.days
    kept = (end - event.event_date).days + 1
    rest = request.weekly_rest_day.number
    weights = tuple(
        Decimal(bool(payable_days(method, day, day, rest))) for day in dates
    )
    week = worker_week(
        request.work_pattern,
        Decimal(request.full_time_week_days or 1),
        request.full_time_week_days,
        rest,
    )
    by_hour = (
        tuple(week.hours.get(day.weekday(), Decimal(0)) for day in dates)
        if week.stated
        else weights
    )
    hours = _kept_units(event.hours, by_hour, kept)
    if not hours:
        return None
    days = event.working_days
    if days is not None:
        days = (
            int(
                _kept_units(Decimal(days), weights, kept).to_integral_value(
                    rounding=ROUND_HALF_UP
                )
            )
            or None
        )
    return replace(event, end_date=end, hours=hours, working_days=days)


def with_employed_absences(
    request: PeriodCalculationRequest, ccnl: CCNL
) -> PeriodCalculationRequest:
    """Return the request with its absences clipped to the end of employment.

    The request validators have already rejected events beginning after it.

    Returns:
        The original request when no event changes; otherwise the clipped ones.
    """
    employment = request.employment_period
    if employment is None or employment.ended_on is None:
        return request
    rules = None if ccnl.work_rules is None else ccnl.work_rules.absence_rules
    method = month_method(
        getattr(rules, "daily_divisor_method", None), request.full_time_week_days
    )
    end = employment.ended_on
    events = tuple(
        clipped
        for event in request.events
        if (clipped := _clip(event, end, request, method)) is not None
    )
    return request if events == request.events else replace(request, events=events)
