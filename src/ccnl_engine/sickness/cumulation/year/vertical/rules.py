"""Comporto of a vertical or mixed part time, in agreed working days.

Commercio Art. 89 c. 3: "Nel rapporto di lavoro a tempo parziale di tipo
verticale o misto il lavoratore ha diritto alla conservazione del posto per
un periodo massimo non superiore alla metà delle giornate lavorative
concordate fra le parti in un anno solare".  The agreed days of the year are
those the :class:`~ccnl_engine.employment.fact.inputs.WorkPattern` works:
a weekday with hours, in a month worked, national holidays left out; the
sick days counted are those of the same set, so a sick day the pattern does
not work moves nothing.  The whole calendar year is the base, as the 180
days of a full time are not prorated over a partial year.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ccnl_engine.employment.fact.inputs import WorkPattern
    from ccnl_engine.sickness.cumulation.worker import SicknessWorker
    from ccnl_engine.sickness.cumulation.year.rules import YearTreatment

__all__ = ["agreed_days", "vertical_beyond"]

#: Full-time working days of the week when the request does not state them.
_SHORT_WEEK = 5


def _works(pattern: WorkPattern, week_days: int, day: date) -> bool:
    if not pattern.works_in(day.month):
        return False
    hours = pattern.weekday_hours
    return day.weekday() < week_days if hours is None else hours[day.weekday()] > 0


def agreed_days(worker: SicknessWorker, first: date, last: date) -> frozenset[date]:
    """Return the agreed working days of the pattern from ``first`` to ``last``.

    Returns:
        The days the work pattern works, national holidays left out; empty
        without a pattern.  A pattern without weekday hours works the first
        ``week_days`` days of the week, five when not stated.
    """
    pattern = worker.work_pattern
    if pattern is None or last < first:
        return frozenset()
    week = worker.week_days or _SHORT_WEEK
    off = (
        frozenset() if worker.holidays is None else worker.holidays.between(first, last)
    )
    days = (first + timedelta(days=n) for n in range((last - first).days + 1))
    return frozenset(d for d in days if d not in off and _works(pattern, week, d))


def vertical_beyond(treatment: YearTreatment, day: date) -> bool | None:
    """Return whether ``day`` is past the comporto of a vertical part time.

    Returns:
        Whether the agreed days of the calendar year of ``day`` the
        episodes cover up to ``day`` exceed ``vertical_agreed_share`` of the
        agreed days of the whole year; ``None`` when the band has no share,
        the worker no pattern, or the episode is a serious illness, whose
        extension (Arts. 196-197) stays counted in calendar days.
    """
    band, worker = treatment.band, treatment.worker
    share = None if band is None else band.vertical_agreed_share
    if share is None or worker.work_pattern is None:
        return None
    if treatment.episode.serious_illness:
        return None
    year = agreed_days(worker, date(day.year, 1, 1), date(day.year, 12, 31))
    first = date(day.year, 1, 1)
    sick = 0
    for episode in (*treatment.earlier, treatment.episode):
        span = episode.within(first, day)
        if span is not None:
            sick += len(agreed_days(worker, span[0], span[1]))
    return sick > share * len(year)
