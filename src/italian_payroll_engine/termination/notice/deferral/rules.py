"""The absences a dismissal notice may not start in.

FIAVET art. 190 c. 4 and Industria turistica art. 139: "Nei casi di
licenziamento il preavviso non può avere inizio né durante la malattia né
durante le ferie."  Unlike a suspension (:mod:`..absences`), the absence
only moves the start: the notice starts as if the act had been received on
the last day of the absence, and runs on from there.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.balance.competence.validators import Span
    from italian_payroll_engine.calendar.holiday.models import NationalHolidays
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.termination.notice.models import NoticeRules
    from italian_payroll_engine.termination.notice.rules import NoticePeriod

__all__ = ["deferral_absences", "deferred", "ferie_span", "notice_spans"]

_DAY = timedelta(days=1)
#: How long the state keeps the absences of the closed runs: a notice runs
#: for months, not years.
_KEPT = timedelta(days=366)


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


def notice_spans(ctx: RunContext) -> tuple[tuple[Span, ...], tuple[Span, ...]]:
    """Return the ferie and work injury spans known after the run.

    Those of the closed runs (the opening state) and those of the run, kept
    for a year before its month: a notice received or running in an earlier
    month still sees them, and the ferie are not taken again.

    Returns:
        The ferie spans and the injury spans, each distinct and in day order.
    """
    accrual = ctx.opening.accrual
    events = ctx.request.events
    holidays = ctx.repo.load_national_holidays()
    week = ctx.request.full_time_week_days
    ferie = {
        *accrual.ferie_spans,
        *(
            ferie_span(e, week, holidays)
            for e in events
            if isinstance(e, LeaveTakenEvent) and e.bucket is LeaveBucket.FERIE
        ),
    }
    injuries = {
        *accrual.injury_spans,
        *((e.injury_on, e.ended_on) for e in events if isinstance(e, WorkInjuryEvent)),
    }
    period = ctx.request.period_id
    kept = date(period.year, period.month, 1) - _KEPT
    return (
        tuple(sorted(s for s in ferie if s[1] >= kept)),
        tuple(sorted(s for s in injuries if s[1] >= kept)),
    )


def deferral_absences(
    ctx: RunContext, rules: NoticeRules | None
) -> tuple[tuple[date, date], ...]:
    """Return the absences a dismissal notice of the run may not start in.

    Returns:
        The sickness episodes, the work injuries and the ferie of the state
        and of the run, for a CCNL that defers the start; none otherwise.
    """
    if rules is None or not rules.start_deferred_on_dismissal:
        return ()
    episodes = {e.episode_id: e for e in ctx.opening.accrual.sickness_episodes}
    episodes.update(
        (e.episode_id, e) for e in ctx.request.events if isinstance(e, SicknessEpisode)
    )
    ferie, injuries = notice_spans(ctx)
    spans = [(e.started_on, e.ended_on) for e in episodes.values()]
    return tuple(sorted({*spans, *injuries, *ferie}))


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
