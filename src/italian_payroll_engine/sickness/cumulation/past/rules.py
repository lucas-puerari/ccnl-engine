"""The sick days past the comporto, for the institutes a CCNL ends with it.

A CCNL may count a sickness for the extra months or the ferie "nei limiti della
conservazione del posto".  The days past it are counted as the sick pay counts
them, with the same facts of the worker.  With a seniority not stated the longest
comporto is read, with a contract of unknown length the one of a permanent worker:
the run of the sick days reports the missing fact, and no day is cut on a guess.
The days a certified disability adds to the comporto are past it too, told apart:
in them "non decorrerà la retribuzione e l'anzianità in riferimento ad ogni
[istituto]" (Informatica Unimatica, renewal of 8 April 2025, p. 7).
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.cumulation.extended.rules import disability_unpaid
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.cumulation.vertical.rules import (
    with_vertical_limits,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )
    from italian_payroll_engine.sickness.integration.models import SicknessRules

__all__ = ["DaysPastComporto", "days_past_comporto", "still_accrued"]


@dataclass(frozen=True)
class DaysPastComporto:
    """The sick days past the comporto.

    Attributes:
        every: All of them, the days a certified disability adds included.
        disability: The days without pay a certified disability adds alone.
    """

    every: frozenset[date] = frozenset()
    disability: frozenset[date] = frozenset()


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


def days_past_comporto(
    events: Iterable[WorkEvent],
    recorded: Iterable[SicknessEpisode],
    rules: SicknessRules,
    cumulation: SicknessCumulation,
    worker: SicknessWorker | None = None,
) -> DaysPastComporto:
    """Return the sick days past the comporto of ``cumulation``.

    Args:
        events: Every event of the year, of any run.
        recorded: The episodes the opening state records.
        rules: The sickness rules of the CCNL.
        cumulation: Their cumulation, with the comporto.
        worker: The facts that select the comporto; ``None`` for none stated.

    Returns:
        The days counted past the limit, and those of them a disability adds.
    """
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
    added: set[date] = set()
    for rank, episode in enumerate(episodes):
        earlier = tuple(episodes[:rank])
        treatment = CumulativeTreatment(rules, cumulation, episode, earlier, worker)
        days = (episode.started_on + timedelta(days=n) for n in range(episode.days))
        limit = treatment.comporto_limit()
        past = [day for day in days if treatment.comporto_count(day) > limit]
        late.update(past)
        added.update(day for day in past if disability_unpaid(treatment, (day, day)))
    return DaysPastComporto(every=frozenset(late), disability=frozenset(added))


def still_accrued(cumulation: SicknessCumulation | None) -> str:
    """Return what a run accrues on the unpaid days a disability adds.

    Returns:
        The words of its notice, without the ratei where the CCNL ends them
        with the comporto, nor the leave where it stops it in those days.
    """
    leave = None if cumulation is None else cumulation.leave_past_comporto
    if leave is not None and leave.disability_days:
        return (
            "stops the ratei, the permits and the ferie above the four weeks of "
            "the law and goes on accruing TFR"
        )
    if cumulation is not None and cumulation.extra_months_within_comporto:
        return "stops the ratei and goes on accruing ferie, permits, TFR"
    return "goes on accruing ratei, ferie, permits, TFR"
