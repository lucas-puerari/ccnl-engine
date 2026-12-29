"""Overtime sent as a Sunday with the rest on another day, on the rest day.

``OvertimeKind.SUNDAY`` and ``NIGHT_SUNDAY`` are the Sunday of a worker who
rests on another day.  When Sunday is the weekly rest day of the run the work
is that of the rest day, which many CCNLs pay more (Federmeccanica art. 7:
55%, not 35%).  The run pays the event as sent and names the right kind.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import MissingRequiredFactError, MissingRuleError
from italian_payroll_engine.working_time.event_kinds import OvertimeKind
from italian_payroll_engine.working_time.overtime.policies import resolve_overtime_rate

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.event.facade import OvertimeEvent
    from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
    from italian_payroll_engine.working_time.overtime.policies import OvertimeRate

    type Pay = tuple[Decimal, Decimal | None, tuple[Decimal, ...]]

__all__ = ["SUNDAY_IS_REST_DAY", "rest_day_notices"]

#: Issue of overtime on the rest day sent as the Sunday of who rests elsewhere.
SUNDAY_IS_REST_DAY = "sunday_overtime_on_the_weekly_rest_day"
_ON_THE_REST_DAY = {
    OvertimeKind.SUNDAY: (OvertimeKind.REST_DAY, ""),
    OvertimeKind.NIGHT_SUNDAY: (
        OvertimeKind.NIGHT_HOLIDAY,
        " (night, where the CCNL does not pay the rest day like a holiday)",
    ),
}


def rest_day_notices(
    event: OvertimeEvent, rate: OvertimeRate, bands: CCNLOvertimeBands
) -> tuple[CalculationIssue, ...]:
    """Return the notice of a Sunday kind stated on the weekly rest day.

    Args:
        event: The overtime event as sent.
        rate: The rate it is paid with.
        bands: The overtime bands of the run, with its rest day.

    Returns:
        The provisional notice; none for another kind or day, for a rate the
        caller states and where the CCNL pays the rest day the same.
    """
    rest = bands.day.rest_day
    if event.kind not in _ON_THE_REST_DAY or rest is None or not rate.derived:
        return ()
    right, unless = _ON_THE_REST_DAY[event.kind]
    if not rest.is_day_of(event.event_date):
        return ()
    if _paid_as(event, right, bands) == _pay(rate):
        return ()
    message = (
        f"{event.event_date.isoformat()} is the weekly rest day of the run "
        "(Employment.weekly_rest_day, Sunday unless stated), and overtime of "
        f"kind {event.kind.value} is that of a worker who rests on another "
        f"day: send kind {right.value}{unless}, "
        "or state the day of the rest"
    )
    return (
        CalculationIssue(
            SUNDAY_IS_REST_DAY,
            message,
            CalculationStatus.PROVISIONAL,
            capability="overtime",
            cause=IssueCause.CONDITION,
        ),
    )


def _pay(rate: OvertimeRate) -> Pay:
    """Return what sets the pay of ``rate``, with the tiers it leaves out.

    Returns:
        The multiplier weighted on the tiers the hours reach, the hourly
        amount, and the supplement of each unplaced tier.
    """
    return rate.multiplier, rate.hourly_amount, tuple(r for _, r in rate.tiers)


def _paid_as(
    event: OvertimeEvent, kind: OvertimeKind, bands: CCNLOvertimeBands
) -> Pay | None:
    """Return the pay ``event`` would have as work of ``kind``.

    The event takes its own place among those of the day, which its daily
    tiers need.

    Returns:
        ``None`` when the CCNL has no rate for it or needs the worker's roles.
    """
    other = replace(event, kind=kind)
    overtime = tuple(other if e is event else e for e in bands.day.overtime)
    placed = replace(bands, day=replace(bands.day, overtime=overtime))
    try:
        return _pay(resolve_overtime_rate(other, placed))
    except (MissingRuleError, MissingRequiredFactError):
        return None
