"""Split domestic mission days between documented receipts and daily allowances."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.variable_pay.travel.models import TravelTerms

_ZERO = Decimal(0)


def _mission(event: TravelAllowanceEvent) -> bool:
    """Identify mission days rather than separate payments.

    Returns:
        Whether the event represents days of a mission, in Italy or abroad.
    """
    return not (
        event.relocation
        or event.not_travelled
        or event.mileage_reimbursement is not None
        or event.documented_refund is not None
    )


def _in_italy(event: TravelAllowanceEvent) -> bool:
    """Identify the mission days whose receipts the rule refunds.

    Returns:
        Whether the event represents days of a mission in Italy.
    """
    return not event.abroad and _mission(event)


def _short(event: TravelAllowanceEvent, cutoff: Decimal) -> bool:
    """Check the short-range exclusion.

    Returns:
        Whether the stated distance falls within the short-range exclusion.
    """
    return event.distance_km is not None and event.distance_km <= cutoff


def _month_days(
    event: TravelAllowanceEvent,
    events: tuple[TravelAllowanceEvent, ...],
    cutoff: Decimal,
) -> tuple[int, int]:
    """Count the qualifying mission days of the calendar month of a block.

    The days abroad count too: the ABI clause names the days of mission of
    the month, and limits only the refund to the missions in Italy.

    Returns:
        The days before the block, and those of the whole month with it.
    """
    before = after = 0
    reached = False
    day = event.event_date
    for other in events:
        if other is event:
            reached = True
            continue
        when = other.event_date
        if (
            (when.year, when.month) != (day.year, day.month)
            or not _mission(other)
            or _short(other, cutoff)
        ):
            continue
        if reached:
            after += other.days
        else:
            before += other.days
    return before, before + event.days + after


def monthly_receipts(
    event: TravelAllowanceEvent, terms: TravelTerms | None, diaria: Decimal
) -> tuple[int, Decimal]:
    """Return days that do not get a diaria and the approved receipt per day.

    The run supplies the month's chronologically ordered mission blocks.
    Caller-settled daily amounts are not repriced. Short-range missions
    neither consume the quota nor pay board or lodging under this rule.
    Past the quota the diaria covers every day of the month, except for the
    categories the rule never pays it on the first days.

    Returns:
        The number of days without a diaria and the capped refund per day.
    """
    rules = None if terms is None else terms.rules
    term = None if rules is None else rules.monthly_mission_receipts
    if (
        terms is None
        or term is None
        or event.event_date < term.effective_from
        or event.daily_amount is not None
        or not _in_italy(event)
    ):
        return 0, _ZERO
    cutoff = term.short_range_km
    if _short(event, cutoff):
        return event.days, _ZERO
    before, month = _month_days(event, terms.events, cutoff)
    if month > term.receipt_days and terms.category not in term.always_for:
        return 0, _ZERO
    left = max(0, term.receipt_days - before)
    return min(event.days, left), min(event.documented_expenses or _ZERO, diaria)
