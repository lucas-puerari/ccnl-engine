"""Comporto of a vertical or mixed part time, in agreed working days.

Commercio Art. 89 c. 3: "Nel rapporto di lavoro a tempo parziale di tipo
verticale o misto il lavoratore ha diritto alla conservazione del posto per
un periodo massimo non superiore alla metà delle giornate lavorative
concordate fra le parti in un anno solare".  The "anno solare" is the 365 days
that end on the sick day (Cass. 5288/2023, point 29, on the same words of the
article on the 180 days).  The agreed days are those the
:class:`~italian_payroll_engine.employment.fact.inputs.WorkPattern` works: a weekday
with
hours, in a month worked, national holidays left out; the sick days counted
are those of the same set.  A sick day the pattern does not work moves nothing:
it takes the count of the agreed day before it.  The whole 365 days are the
base, as the 180 days of a full time are not prorated over a shorter
employment.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.full_time.rules import is_vertical

if TYPE_CHECKING:
    from italian_payroll_engine.employment.fact.inputs import WorkPattern
    from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
    from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment

__all__ = ["agreed_days", "vertical_beyond", "year_start"]

#: Full-time working days of the week when the request does not state them.
_SHORT_WEEK = 5
#: Days of the "anno solare" before the day it ends on.
_YEAR_BEFORE = timedelta(days=364)


def year_start(day: date) -> date:
    """Return the first of the 365 days that end on ``day``.

    Returns:
        The day 364 days before.
    """
    return day - _YEAR_BEFORE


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


def vertical_beyond(
    treatment: YearTreatment, day: date, known_from: date | None = None
) -> bool | None:
    """Return whether ``day`` is past the comporto of a vertical part time.

    Args:
        treatment: The treatment of the episode.
        day: The sick day.
        known_from: Day before which the sick days are not known, every day
            of the employment before it counted as sick; ``None`` for none.

    Returns:
        Whether the agreed days the episodes cover in the 365 days that end
        on ``day`` exceed ``vertical_agreed_share`` of all the agreed days
        of those 365; ``None`` when the band has no share, the worker no
        vertical pattern, or the episode is a serious illness, whose extension (Arts.
        196-197) stays counted in calendar days.
    """
    band, worker = treatment.band, treatment.worker
    share = None if band is None else band.vertical_agreed_share
    if share is None or not is_vertical(worker.work_pattern, worker.week_days):
        return None
    if treatment.episode.serious_illness:
        return None
    last = max(agreed_days(worker, year_start(day), day), default=day)
    first = year_start(last)
    episodes = (*treatment.earlier, treatment.episode)
    spans = [span for e in episodes if (span := e.within(first, last)) is not None]
    if known_from is not None:
        start = max(first, worker.hired_on or first)
        spans.append((start, known_from - timedelta(days=1)))
    sick = sum(len(agreed_days(worker, *span)) for span in spans)
    return sick > share * len(agreed_days(worker, first, last))
