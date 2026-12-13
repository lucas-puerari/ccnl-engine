"""The events of a run checked against the employment they belong to.

An event the employment does not hold would book pay the worker is not
owed: two settlements of the same TFR, a settlement before the termination
it settles, overtime or an absence on a day before the hire or after the
end, a day of paternity leave in two events.  The request refuses them at
construction.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.absence.inputs import AbsenceEvent
from ccnl_engine.absence.insured.inputs import PaternityLeaveEvent
from ccnl_engine.compensation.hardship.inputs import HardshipWorkEvent
from ccnl_engine.leave.inputs import LeaveTakenEvent
from ccnl_engine.termination.inputs import TerminationTFREvent
from ccnl_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from ccnl_engine.working_time.inputs import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    ShiftWorkEvent,
)
from ccnl_engine.working_time.standby.inputs import StandbyEvent

if TYPE_CHECKING:
    from collections.abc import Iterator
    from datetime import date

    from ccnl_engine.employment.period.inputs import EmploymentPeriod

__all__ = ["WORK_DAY_EVENTS", "event_errors"]

#: Events of work done or not done on a day: a day outside the employment
#: has no work.  Arrears, bonuses, a notice act and the like may be dated
#: apart from the days of work and are not checked here.
WORK_DAY_EVENTS = (
    AbsenceEvent,
    HardshipWorkEvent,
    HolidayWorkEvent,
    LeaveTakenEvent,
    NightShiftEvent,
    OvertimeEvent,
    ShiftWorkEvent,
    StandbyEvent,
    TravelAllowanceEvent,
)


def _settlement_errors(
    events: tuple[object, ...], employment: EmploymentPeriod | None
) -> Iterator[str]:
    settlements = [e for e in events if isinstance(e, TerminationTFREvent)]
    if len(settlements) > 1:
        yield (
            f"{len(settlements)} TerminationTFREvent in one run: an employment is "
            "settled once, state the settlement once"
        )
    if employment is None:
        return
    for event in settlements:
        if employment.ended_on is None:
            yield (
                f"TerminationTFREvent of {event.event_date}: the employment has no "
                "end (EmploymentPeriod.ended_on), so there is no TFR to settle"
            )
        elif event.event_date != employment.ended_on:
            yield (
                f"TerminationTFREvent of {event.event_date}: the employment ends on "
                f"{employment.ended_on}; the settlement is dated on the end, even "
                "when paid later"
            )


def _work_day_errors(
    events: tuple[object, ...], employment: EmploymentPeriod | None
) -> Iterator[str]:
    if employment is None:
        return
    first, last = employment.started_on, employment.ended_on
    for event in events:
        if not isinstance(event, WORK_DAY_EVENTS):
            continue
        day = event.event_date
        if day < first or (last is not None and day > last):
            yield (
                f"{type(event).__name__} of {day} is outside the employment "
                f"({first} to {last}): no work is owed on that day"
            )


def _paternity_errors(events: tuple[object, ...]) -> Iterator[str]:
    seen: set[date] = set()
    leaves = sorted(
        (e for e in events if isinstance(e, PaternityLeaveEvent)),
        key=lambda e: e.days[0],
    )
    counted = 0
    for event in leaves:
        # One birth a run: a later part of the leave counts the earlier ones.
        if counted and event.days_taken_before < counted:
            yield (
                f"PaternityLeaveEvent of {event.event_date}: an earlier part of the "
                f"leave in the run holds {counted} day(s), and days_taken_before "
                f"states {event.days_taken_before}; a part counts the days before it"
            )
        counted = event.days_taken_before + len(event.days)
        twice = sorted(seen.intersection(event.days))
        if twice:
            yield (
                f"PaternityLeaveEvent of {event.event_date}: {len(twice)} day(s) "
                f"from {twice[0]} are in another paternity event of the run; a "
                "day of leave is paid once"
            )
        seen.update(event.days)


def event_errors(
    events: tuple[object, ...], employment: EmploymentPeriod | None
) -> tuple[str, ...]:
    """Return why the events of a run do not fit its employment.

    Args:
        events: The events of the run.
        employment: The employment period, ``None`` when not tracked.

    Returns:
        One reason per event that does not fit, empty when all fit.
    """
    return (
        *_settlement_errors(events, employment),
        *_work_day_errors(events, employment),
        *_paternity_errors(events),
    )
