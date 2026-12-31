"""Prevent a certified inpatient sickness day from consuming vacation."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.models import AbsenceRules
    from italian_payroll_engine.events import WorkEvent


def _overlaps(event: WorkEvent, stays: tuple[tuple[date, date], ...]) -> bool:
    """Check a vacation entry against documented stays.

    Returns:
        Whether the explicitly dated entry is within a stay.
    """
    return (
        isinstance(event, LeaveTakenEvent)
        and event.bucket is LeaveBucket.FERIE
        and event.quantity <= 1
        and any(first <= event.event_date <= last for first, last in stays)
    )


def without_hospital_vacation(
    events: tuple[WorkEvent, ...], rules: AbsenceRules | None
) -> tuple[WorkEvent, ...]:
    """Remove dated vacation debits suspended by reported inpatient dates.

    Returns:
        The events with those single-date debits removed, without changing
        sickness or presuming the dates of a multi-day aggregate debit.
    """
    if rules is None or rules.hospital_suspends_vacation is None:
        return events
    stays = tuple(
        span
        for event in events
        if isinstance(event, SicknessEpisode)
        for span in event.hospital_stays or ()
    )
    return tuple(event for event in events if not _overlaps(event, stays))
