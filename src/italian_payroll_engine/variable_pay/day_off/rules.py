"""The pay of a variable element for the paid days and hours off of a month."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.polling_duty.inputs import PollingDutyEvent
from italian_payroll_engine.employment.full_time.rules import part_time_ratio
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.study.inputs import StudyPermitEvent

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["day_off_pay"]

_ZERO = Decimal(0)
_ONE = Decimal(1)


def _days_off(events: Iterable[object]) -> Decimal:
    """Return the paid days off the events state.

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
    """Return the paid hours off the events state.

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


def day_off_pay(
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    competence: date,
    monthly: Decimal,
    events: Iterable[object],
    other_days: Decimal = _ZERO,
) -> Decimal:
    """Return ``monthly`` for the paid days and hours off of ``events``.

    An hour is that of the residual permits: a part-time worker's monthly
    amount is of the hours of the part time.

    Returns:
        The amount over the ferie divisor of the CCNL for each day and over
        its hourly divisor for each hour, unrounded; zero without a ferie
        divisor.
    """
    work = ccnl.work_rules
    leave = None if work is None else work.leave_rules
    basis = None if leave is None else leave.for_roles(request.roles).termination
    divisor = None if basis is None else basis.ferie_divisor
    if divisor is None:
        return _ZERO
    stated = tuple(events)
    hourly = ccnl.parameters.hourly_divisor.value_at(competence)
    ratio = part_time_ratio(request) or _ONE
    pay = (_days_off(stated) + other_days) * monthly / divisor
    return pay + _hours_off(stated) * monthly / (hourly * ratio)
