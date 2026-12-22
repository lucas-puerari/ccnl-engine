"""The study permits of a run or a plan checked against each other."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.leave.study.inputs import StudyPermitEvent
from ccnl_engine.leave.study.models import StudyPermitKind

if TYPE_CHECKING:
    from collections.abc import Iterable
    from decimal import Decimal

__all__ = ["study_permit_errors"]

#: First month of a three-year period of the right to study (Commercio art.
#: 174: "a decorrere dal l° ottobre 1976"), when the count may start again.
_OCTOBER = 10


def _span(event: StudyPermitEvent) -> tuple[StudyPermitKind, int, bool]:
    """Return the span of a year whose permits surely share one allowance.

    Returns:
        The kind and the year; for the right to study, also whether the day
        is from 1 October, where a new period may start.
    """
    day = event.event_date
    restarts = event.kind is StudyPermitKind.RIGHT_TO_STUDY and day.month >= _OCTOBER
    return event.kind, day.year, restarts


def study_permit_errors(events: Iterable[object]) -> tuple[str, ...]:
    """Return why the study permits do not count the ones before them.

    Counted as listed: two equal events are two permits.

    Returns:
        One reason per event whose ``hours_taken_before`` is less than the
        hours of the earlier events of its kind in the same span.
    """
    permits = sorted(
        (e for e in events if isinstance(e, StudyPermitEvent)),
        key=lambda e: (e.event_date, e.hours_taken_before),
    )
    errors: list[str] = []
    taken: dict[tuple[StudyPermitKind, int, bool], Decimal] = {}
    for event in permits:
        span = _span(event)
        before = taken.get(span)
        if before is not None and event.hours_taken_before < before:
            errors.append(
                f"StudyPermitEvent of {event.event_date}: earlier {event.kind} "
                f"permits hold {before} hours, and hours_taken_before states "
                f"{event.hours_taken_before}; a permit counts the hours before it"
            )
        taken[span] = event.hours_taken_before + event.hours
    return tuple(errors)
