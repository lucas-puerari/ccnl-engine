"""The study permits of a run or a plan checked against each other."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.leave.study.inputs import StudyPermitEvent
from italian_payroll_engine.leave.study.models import StudyPermitKind

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date
    from decimal import Decimal

__all__ = ["study_permit_errors"]

#: Start of the first three-year period of the right to study (Commercio art.
#: 174: "all'inizio di ogni triennio - a decorrere dal l° ottobre 1976").
_FIRST_YEAR, _FIRST_MONTH, _YEARS = 1976, 10, 3


def _span(event: StudyPermitEvent) -> tuple[StudyPermitKind, int]:
    """Return the period whose permits share one allowance.

    Returns:
        The kind, with the calendar year for the exams or the number of the
        three-year period from 1 October 1976 for the right to study (1
        October 2024 to 30 September 2027 is the 17th, numbered 16).
    """
    day = event.event_date
    if event.kind is StudyPermitKind.EXAM_PREPARATION:
        return event.kind, day.year
    begun = day.year - _FIRST_YEAR - (day.month < _FIRST_MONTH)
    return event.kind, begun // _YEARS


def day_permit_errors(permits: Iterable[StudyPermitEvent]) -> list[str]:
    """Check the ordered exam days against earlier declared usage.

    Returns:
        Errors for repeated dates or a counter that ignores earlier permits.
    """
    errors: list[str] = []
    dates: set[date] = set()
    taken: dict[int, int] = {}
    for event in permits:
        before = event.days_taken_before
        if before is None:
            continue
        day = event.event_date
        if day in dates or before < taken.get(day.year, 0):
            errors.append(
                f"StudyPermitEvent of {day}: a day permit must be unique "
                "and account for days_taken_before in its calendar year"
            )
        dates.add(day)
        taken[day.year] = max(taken.get(day.year, 0), before + 1)
    return errors


def study_permit_errors(events: Iterable[object]) -> tuple[str, ...]:
    """Return why the study permits do not count the ones before them.

    Counted as listed: two equal events are two permits.

    Returns:
        One reason per event whose ``hours_taken_before`` is less than the
        hours of the earlier events of its kind in the same period.
    """
    permits = sorted(
        (e for e in events if isinstance(e, StudyPermitEvent)),
        key=lambda e: (e.event_date, e.hours_taken_before),
    )
    errors = day_permit_errors(permits)
    taken: dict[tuple[StudyPermitKind, int], Decimal] = {}
    for event in permits:
        if event.days_taken_before is not None:
            continue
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
