"""The sick days of a run that mature less leave than a day of service.

The four weeks of ferie of the law mature in any sickness; a CCNL may stop what it
adds to them, and its permits, past the comporto
(:class:`~italian_payroll_engine.sickness.comporto.leave.models.LeavePastComporto`).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.cumulation.past.rules import days_past_comporto
from italian_payroll_engine.sickness.cumulation.worker.models import worker_of
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["LeaveCut", "leave_cut", "ordinary_sick_days"]

_LONG_ILLNESS_DAYS = 150


@dataclass(frozen=True)
class LeaveCut:
    """The sick days that stop a part of the leave.

    Attributes:
        ferie: Days that mature the four weeks of the law alone.
        permits: Days that mature no permit.
        known: Whether the category that decides the ferie is stated.
        fifths: Whether a day of ferie is a fifth of the week.
    """

    ferie: frozenset[date] = frozenset()
    permits: frozenset[date] = frozenset()
    known: bool = True
    fifths: bool = False


def leave_cut(ctx: RunContext) -> LeaveCut:
    """Return the sick days of the month of the run that stop a part of the leave.

    Returns:
        Those past the comporto, by the clause of the CCNL; none without it.
        With the category not stated the ferie go on, and the cut says so.
    """
    work = ctx.contract.ccnl.work_rules
    rules = None if work is None else work.sickness_rules
    cumulation = None if rules is None else rules.cumulation
    clause = None if cumulation is None else cumulation.leave_past_comporto
    if rules is None or cumulation is None or clause is None:
        return LeaveCut()
    recorded = ctx.opening.accrual.sickness_episodes
    past = days_past_comporto(
        ctx.request.events, recorded, rules, cumulation, worker_of(ctx)
    )
    month = (ctx.request.period_id.year, ctx.request.period_id.month)
    late = frozenset(day for day in past.every if (day.year, day.month) == month)
    added = late & past.disability if clause.disability_days else frozenset()
    permits = late if clause.permits else added
    category = ctx.worker_category
    if category in clause.ferie_categories:
        return LeaveCut(ferie=late, permits=permits, fifths=clause.ferie_in_fifths)
    known = category is not None or not clause.ferie_categories or late == added
    return LeaveCut(
        ferie=added, permits=permits, known=known, fifths=clause.ferie_in_fifths
    )


def ordinary_sick_days(events: Iterable[object]) -> frozenset[date]:
    """Return the sick days no text counts as work toward the reduction hours.

    A single illness of at least 150 days with a stay in hospital, and the days
    of a day hospital or of a life-saving therapy, are counted as work (Gomma
    Plastica art. 9 c. 4).

    Returns:
        The days of the other illnesses among ``events``.
    """
    days: set[date] = set()
    for event in events:
        if not isinstance(event, SicknessEpisode):
            continue
        length = (event.ended_on - event.started_on).days + 1
        if length >= _LONG_ILLNESS_DAYS and event.hospital_stays:
            continue
        days |= {event.started_on + timedelta(days=n) for n in range(length)}
        days -= set(event.excluded_comporto_days or ())
    return frozenset(days)
