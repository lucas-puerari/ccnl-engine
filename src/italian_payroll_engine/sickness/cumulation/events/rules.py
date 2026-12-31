"""The hospital stays the comporto leaves out, per continuous event.

Chimica art. 31 B (renewal of 2025): "Nel caso di unico evento morboso
continuativo ai fini dei suddetti termini di conservazione del posto non
saranno tenuti in considerazione i periodi di ricovero ospedaliero
continuativo di durata superiore a 7 giorni e fino a un massimo di 40
giorni complessivi": the maximum is of each continuous event, the episodes
with no day of work between them (maintainer decision of 2026-12-07,
worker-favourable reading), not of the window
(``HospitalComportoRule.per_event``).
"""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.cumulation.limits import rules as lim

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.sickness.cumulation.limits.rules import DayCount
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["continuous_events", "hospital_left_out"]


def continuous_events(
    episodes: Iterable[SicknessEpisode],
) -> list[list[SicknessEpisode]]:
    """Return the episodes grouped in continuous events, in start order.

    Returns:
        Groups of episodes each starting by the day after the previous one
        ends.
    """
    events: list[list[SicknessEpisode]] = []
    for episode in sorted(episodes, key=lambda e: e.started_on):
        last = events[-1][-1] if events else None
        if last is not None and episode.started_on <= last.ended_on + timedelta(days=1):
            events[-1].append(episode)
        else:
            events.append([episode])
    return events


def hospital_left_out(
    cumulation: SicknessCumulation,
    episodes: list[SicknessEpisode],
    first: date,
    day: date,
    *,
    serious: bool,
    days: DayCount,
) -> int:
    """Return the days of hospital stays the comporto leaves out on ``day``.

    Returns:
        For a rule ``per_event``, the days of the stays longer than its
        ``more_than_days`` within ``first`` to ``day``, at most
        ``max_days`` of each continuous event; else
        :func:`~italian_payroll_engine.sickness.cumulation.limits.rules.hospital_excluded`.
    """
    rule = cumulation.hospital_comporto
    if rule is None or not rule.per_event:
        return lim.hospital_excluded(
            cumulation, episodes, first, day, serious=serious, days=days
        )
    total = 0
    for event in continuous_events(episodes):
        stays = [
            stay
            for episode in event
            for stay in episode.hospital_stays or ()
            if (stay[1] - stay[0]).days + 1 > rule.more_than_days
        ]
        found = sum(lim.stay_overlap(s, first, day, days) for s in stays)
        total += min(found, rule.max_days)
    return total
