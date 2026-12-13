"""The sickness and work injuries that suspend a notice.

Assofarm art. 43 c. 6: "Il periodo di preavviso non può avere inizio nel
decorso di comprovata malattia od infortunio, e la malattia e l'infortunio
inoltre interrompono il periodo di preavviso."  A CCNL that says so counts
the days of notice outside the documented absences: an absence on the first
day delays it, one within it moves its end by as many days.  The absences
are the sickness episodes of the state and of the run, and the work
injuries of the run.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.inputs import WorkInjuryEvent
from ccnl_engine.sickness.models import SicknessEpisode
from ccnl_engine.termination.notice.rules import NoticePeriod

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.termination.notice.models import NoticeRules

__all__ = ["notice_absences", "suspended"]

_DAY = timedelta(days=1)


def notice_absences(
    ctx: RunContext, rules: NoticeRules | None
) -> tuple[tuple[date, date], ...]:
    """Return the absences that suspend the notice of the run.

    Returns:
        The first and last day of each documented sickness and work injury,
        for a CCNL whose notice they suspend; none otherwise.
    """
    if rules is None or not rules.suspended_by_absence:
        return ()
    episodes = {e.episode_id: e for e in ctx.opening.accrual.sickness_episodes}
    episodes.update(
        (e.episode_id, e) for e in ctx.request.events if isinstance(e, SicknessEpisode)
    )
    injuries = tuple(
        (e.injury_on, e.ended_on)
        for e in ctx.request.events
        if isinstance(e, WorkInjuryEvent)
    )
    sick = tuple((e.started_on, e.ended_on) for e in episodes.values())
    return tuple(sorted(sick + injuries))


def suspended(
    period: NoticePeriod, absences: tuple[tuple[date, date], ...]
) -> NoticePeriod:
    """Return ``period`` with its days counted outside ``absences``.

    Returns:
        The period whose first day is the first one not absent and whose last
        day completes its days of notice; ``period`` without an absence in it.
    """

    def absent(day: date) -> bool:
        return any(first <= day <= last for first, last in absences)

    if not any(
        first <= period.last_day and period.first_day <= last
        for first, last in absences
    ):
        return period
    target = period.counted
    moved = replace(period, absences=absences)
    day, counted, start = period.first_day - _DAY, 0, None
    while counted < target:
        day += _DAY
        if not absent(day):
            start = start or day
            counted += moved.counts(day)
    first = start or period.first_day
    gaps = sum(absent(first + timedelta(days=n)) for n in range((day - first).days + 1))
    return replace(moved, first_day=first, last_day=day, absent_days=gaps)
