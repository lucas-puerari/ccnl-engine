"""The absences a dismissal notice may not start in.

FIAVET art. 190 c. 4 and Industria turistica art. 139: "Nei casi di
licenziamento il preavviso non può avere inizio né durante la malattia né
durante le ferie."  Unlike a suspension (:mod:`..absences`), the absence
only moves the start: the notice starts as if the act had been received on
the last day of the absence, and runs on from there.
"""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.inputs import WorkInjuryEvent
from ccnl_engine.leave.inputs import LeaveTakenEvent
from ccnl_engine.leave.types import LeaveBucket
from ccnl_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import date

    from ccnl_engine.calendar.holiday.models import NationalHolidays
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.termination.notice.models import NoticeRules
    from ccnl_engine.termination.notice.rules import NoticePeriod

__all__ = ["deferral_absences", "deferred", "ferie_span"]

_DAY = timedelta(days=1)


def ferie_span(
    event: LeaveTakenEvent, week_days: int | None, holidays: NationalHolidays | None
) -> tuple[date, date]:
    """Return the first and last day of the ferie of ``event``.

    Its working days run Monday to Friday on a five-day week, Monday to
    Saturday otherwise, national holidays left out.

    Returns:
        The day of the event and the day its last working day falls on.
    """
    weekdays = 5 if week_days == 5 else 6
    day, counted = event.event_date - _DAY, 0
    while counted < event.quantity:
        day += _DAY
        if day.weekday() < weekdays and not (
            holidays is not None and holidays.is_holiday(day)
        ):
            counted += 1
    return event.event_date, day


def deferral_absences(
    ctx: RunContext, rules: NoticeRules | None
) -> tuple[tuple[date, date], ...]:
    """Return the absences a dismissal notice of the run may not start in.

    Returns:
        The sickness episodes of the state and of the run, the work injuries
        and the ferie of the run, for a CCNL that defers the start; none
        otherwise.
    """
    if rules is None or not rules.start_deferred_on_dismissal:
        return ()
    episodes = {e.episode_id: e for e in ctx.opening.accrual.sickness_episodes}
    events = ctx.request.events
    episodes.update((e.episode_id, e) for e in events if isinstance(e, SicknessEpisode))
    holidays = ctx.repo.load_national_holidays()
    week = ctx.request.full_time_week_days
    spans = [(e.started_on, e.ended_on) for e in episodes.values()]
    spans += [
        (e.injury_on, e.ended_on) for e in events if isinstance(e, WorkInjuryEvent)
    ]
    spans += [
        ferie_span(e, week, holidays)
        for e in events
        if isinstance(e, LeaveTakenEvent) and e.bucket is LeaveBucket.FERIE
    ]
    return tuple(sorted(spans))


def deferred(
    period_from: Callable[[date], NoticePeriod],
    received_on: date,
    absences: tuple[tuple[date, date], ...],
) -> NoticePeriod:
    """Return the notice, its start moved past the absences it falls in.

    Args:
        period_from: The notice of an act received on a day.
        received_on: The day the act was received.
        absences: The absences the notice may not start in.

    Returns:
        The notice of the act; while its first day falls in an absence, the
        notice of an act received on the last day of that absence.  Each
        step starts after the absence, so the loop ends.
    """
    period = period_from(received_on)
    while (last := _covering(period.first_day, absences)) is not None:
        period = period_from(last)
    return period


def _covering(day: date, absences: tuple[tuple[date, date], ...]) -> date | None:
    """Return the last day of the absence ``day`` falls in, if any.

    Returns:
        That day; ``None`` when ``day`` is in no absence.
    """
    return next((last for first, last in absences if first <= day <= last), None)
