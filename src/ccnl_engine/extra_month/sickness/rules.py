"""The days of a sickness past the time it accrues the extra months.

A CCNL may accrue them "nei limiti del periodo di conservazione del posto"
(lavoro domestico art. 39 c. 3, ``SicknessCumulation.extra_months_within_comporto``):
the days past the comporto, counted as the sick pay counts them, with the same
facts of the worker, accrue nothing.  With a seniority not stated the longest
comporto ends the accrual, with a contract of unknown length the one of a permanent
worker: the run of the sick days reports the missing fact, and no day is cut on a
guess.  The days a certified disability adds to it accrue nothing either:
in them "non decorrerà la retribuzione e l'anzianità in riferimento ad ogni
[istituto]" (Informatica Unimatica, renewal of 8 April 2025, p. 7).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from typing import TYPE_CHECKING

from ccnl_engine.sickness.cumulation.rules import CumulativeTreatment, SicknessWorker
from ccnl_engine.sickness.cumulation.vertical.rules import with_vertical_limits
from ccnl_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.event.facade import WorkEvent
    from ccnl_engine.sickness.integration.cumulation import SicknessCumulation

__all__ = ["late_sickness_days"]


def _episodes(
    events: Iterable[WorkEvent], recorded: Iterable[SicknessEpisode]
) -> list[SicknessEpisode]:
    """Return each episode once, by its first day.

    An episode of several months is an event of each run, and the opening
    state records it cut at the end of a run.

    Returns:
        Of the entries of one identifier, the one that ends last.
    """
    stated = (e for e in events if isinstance(e, SicknessEpisode))
    known = {
        e.episode_id: e for e in sorted((*recorded, *stated), key=lambda e: e.ended_on)
    }
    return sorted(known.values(), key=lambda e: e.started_on)


def _longest(cumulation: SicknessCumulation) -> SicknessCumulation:
    """Return ``cumulation`` with its last band for every seniority.

    Returns:
        The cumulation a worker of unknown seniority is counted with.
    """
    last = cumulation.bands[-1].model_copy(update={"seniority_months_from": 0})
    return cumulation.model_copy(update={"bands": (last,)})


def late_sickness_days(
    events: Iterable[WorkEvent],
    recorded: Iterable[SicknessEpisode],
    ccnl: CCNL | None,
    worker: SicknessWorker | None = None,
) -> frozenset[date]:
    """Return the sick days that accrue no extra month.

    Args:
        events: Every event of the year, of any run.
        recorded: The episodes the opening state records.
        ccnl: The contract, whose clause ends the accrual.
        worker: The facts that select the comporto; ``None`` for none stated.

    Returns:
        The days past the comporto; empty without the clause.
    """
    work = None if ccnl is None else ccnl.work_rules
    rules = None if work is None else work.sickness_rules
    cumulation = None if rules is None else rules.cumulation
    if (
        rules is None
        or cumulation is None
        or not cumulation.extra_months_within_comporto
    ):
        return frozenset()
    worker = SicknessWorker() if worker is None else worker
    if len(cumulation.bands) == 1:
        # One comporto: an illness before the seniority counts from is no error.
        worker = replace(worker, seniority=None)
    if worker.seniority is None:
        cumulation = _longest(cumulation)
    if worker.contract_months is None:
        worker = replace(worker, fixed_term=False)
    cumulation = with_vertical_limits(cumulation, worker)
    episodes = _episodes(events, recorded)
    late: set[date] = set()
    for rank, episode in enumerate(episodes):
        earlier = tuple(episodes[:rank])
        treatment = CumulativeTreatment(rules, cumulation, episode, earlier, worker)
        days = (episode.started_on + timedelta(days=n) for n in range(episode.days))
        limit = treatment.comporto_limit()
        late.update(day for day in days if treatment.comporto_count(day) > limit)
    return frozenset(late)
