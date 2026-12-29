"""The sickness and work injuries that suspend a notice.

Assofarm art. 43 c. 6: "Il periodo di preavviso non può avere inizio nel
decorso di comprovata malattia od infortunio, e la malattia e l'infortunio
inoltre interrompono il periodo di preavviso."  A CCNL that says so counts
the days of notice outside the documented absences: an absence on the first
day delays it, one within it moves its end by as many days.  The absences
are the sickness episodes and the work injuries of the state and of the
run.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.termination.notice.deferral.rules import notice_spans
from italian_payroll_engine.termination.notice.rules import NoticePeriod
from italian_payroll_engine.termination.notice.types import NoticeAbsence

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.termination.notice.models import NoticeRules

__all__ = ["notice_absences", "open_absences", "suspended"]

_DAY = timedelta(days=1)


def notice_absences(
    ctx: RunContext, rules: NoticeRules | None
) -> tuple[tuple[date, date], ...]:
    """Return the absences that suspend the notice of the run.

    Returns:
        The first and last day of each documented sickness, work injury,
        ferie and unpaid absence the CCNL says suspends the notice of the
        way the employment ends; none otherwise.
    """
    period = ctx.request.employment_period
    ended_by = None if period is None else period.ended_by
    if rules is None or ended_by not in rules.suspended_on:
        return ()
    return _documented(ctx, rules)


def open_absences(
    ctx: RunContext, rules: NoticeRules | None
) -> tuple[tuple[date, date], ...]:
    """Return the absences that may suspend the notice of a resignation.

    Returns:
        Those the CCNL names, when its clause leaves open whether it is of a
        resignation too; none otherwise.
    """
    if rules is None or not rules.open_on_resignation:
        return ()
    return _documented(ctx, rules)


def _documented(ctx: RunContext, rules: NoticeRules) -> tuple[tuple[date, date], ...]:
    spans: set[tuple[date, date]] = set()
    if NoticeAbsence.SICKNESS in rules.suspended_by:
        episodes = {e.episode_id: e for e in ctx.opening.accrual.sickness_episodes}
        episodes.update(
            (e.episode_id, e)
            for e in ctx.request.events
            if isinstance(e, SicknessEpisode)
        )
        spans.update((e.started_on, e.ended_on) for e in episodes.values())
    kept = {NoticeAbsence.FERIE, NoticeAbsence.INJURY} & set(rules.suspended_by)
    if kept:
        ferie, injuries = notice_spans(ctx)
        spans.update(injuries if NoticeAbsence.INJURY in kept else ())
        spans.update(ferie if NoticeAbsence.FERIE in kept else ())
    if NoticeAbsence.UNPAID in rules.suspended_by:
        spans.update(
            (e.event_date, e.end_date or e.event_date)
            for e in ctx.request.events
            if isinstance(e, AbsenceEvent)
        )
    return tuple(sorted(spans))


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
