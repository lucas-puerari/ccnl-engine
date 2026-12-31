"""Split domestic mission days between documented receipts and daily allowances."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.variable_pay.travel.models import TravelTerms

_ZERO = Decimal(0)


def _domestic(event: TravelAllowanceEvent) -> bool:
    """Identify mission days rather than separate payments.

    Returns:
        Whether the event represents days of a domestic mission.
    """
    return not (
        event.abroad
        or event.relocation
        or event.not_travelled
        or event.mileage_reimbursement is not None
        or event.documented_refund is not None
    )


def _short(event: TravelAllowanceEvent, cutoff: Decimal) -> bool:
    """Check the short-range exclusion.

    Returns:
        Whether the stated distance falls within the short-range exclusion.
    """
    return event.distance_km is not None and event.distance_km <= cutoff


def _prior_days(
    event: TravelAllowanceEvent,
    events: tuple[TravelAllowanceEvent, ...],
    cutoff: Decimal,
) -> int:
    """Count qualifying days before this block.

    Returns:
        Earlier domestic, non-short-range days in the same calendar month.
    """
    used = 0
    day = event.event_date
    for other in events:
        if other is event:
            break
        when = other.event_date
        if (
            (when.year, when.month) == (day.year, day.month)
            and _domestic(other)
            and not _short(other, cutoff)
        ):
            used += other.days
    return used


def monthly_receipts(
    event: TravelAllowanceEvent, terms: TravelTerms | None, diaria: Decimal
) -> tuple[int, Decimal]:
    """Return days that do not get a diaria and the approved receipt per day.

    The run supplies the month's chronologically ordered mission blocks.
    Caller-settled daily amounts are not repriced. Short-range missions
    neither consume the quota nor pay board or lodging under this rule.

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
        or not _domestic(event)
    ):
        return 0, _ZERO
    cutoff = term.short_range_km
    if _short(event, cutoff):
        return event.days, _ZERO
    left = max(0, term.receipt_days - _prior_days(event, terms.events, cutoff))
    return min(event.days, left), min(event.documented_expenses or _ZERO, diaria)
