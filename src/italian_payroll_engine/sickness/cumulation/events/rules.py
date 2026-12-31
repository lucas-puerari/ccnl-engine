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

from datetime import date, timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.cumulation.limits import rules as lim
from italian_payroll_engine.sickness.window.rules import months_after

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.sickness.comporto.models import HospitalComportoRule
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
    if rule is not None and rule.once_from_onset:
        return _onset_suspensions(
            rule, episodes, first, day, days, cumulation.window_years * 12
        )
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


def _onset_suspensions(
    rule: HospitalComportoRule,
    episodes: list[SicknessEpisode],
    first: date,
    day: date,
    days: DayCount,
    months: int,
) -> int:
    """Keep dates of historically eligible suspensions in the window.

    Returns:
        The number of protected absence days.
    """
    eligible, total = date.min, 0
    for event in continuous_events(episodes):
        onset = event[0].started_on
        if not eligible <= onset <= day:
            continue
        dates = _suspension_dates(rule, event, onset, day)
        if dates:
            eligible = months_after(onset, months)
            total += sum(days(d, d) for d in dates if d >= first)
    return total


def _suspension_dates(
    rule: HospitalComportoRule, event: list[SicknessEpisode], onset: date, day: date
) -> set[date]:
    """Find hospital and certified therapy dates within their spans.

    Returns:
        The protected dates known by the day of the calculation.
    """
    last = min(day, onset + timedelta(days=rule.max_days - 1))
    stays = sorted(span for e in event for span in e.hospital_stays or ())
    merged: list[tuple[date, date]] = []
    for start, end in stays:
        if merged and start <= merged[-1][1] + timedelta(days=1):
            previous, prior_end = merged[-1]
            merged[-1] = (previous, max(prior_end, end))
        else:
            merged.append((start, end))
    found = {
        start + timedelta(days=i)
        for start, end in merged
        if (end - start).days + 1 > rule.more_than_days
        for i in range((min(end, last) - start).days + 1)
    }
    if rule.therapy_from_onset_days is not None:
        end = min(day, onset + timedelta(days=rule.therapy_from_onset_days - 1))
        found.update(
            d for e in event for d in e.excluded_comporto_days or () if d <= end
        )
    return found
