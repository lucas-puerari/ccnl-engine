"""Reconstruct the annual counters from previously recorded sick days."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Protocol

from italian_payroll_engine.sickness.day.annual.rules import InpsDays
from italian_payroll_engine.sickness.history.models import INJURY_RECORD_PREFIX

if TYPE_CHECKING:
    from collections.abc import Iterator

    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.day.rules import _Day
    from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory


class DayWalker(Protocol):
    """Walk the classified days, optionally using a known relapse length."""

    def __call__(
        self,
        episode: SicknessEpisode,
        span: tuple[date, date],
        history: SicknessHistory,
        rules: SickPayRules,
        inps: InpsDays,
        *,
        chain_days: int | None = None,
    ) -> Iterator[tuple[date, int, _Day]]:
        """Yield the classified days in the requested span."""


def used_before(
    episode: SicknessEpisode,
    first: date,
    history: SicknessHistory,
    rules: SickPayRules,
    walk: DayWalker,
) -> InpsDays:
    """Return sick days before ``first``, excluding retention-only injury records.

    Returns:
        The days per calendar year of the earlier episodes and of the
        days of ``episode`` before ``first``.
    """
    inps = InpsDays()
    chain_days = history.offset(episode) + episode.days
    ancestors: set[str] = set()
    parent = episode.relapse_of
    while parent is not None:
        ancestors.add(parent)
        previous = next(e for e in history.episodes if e.episode_id == parent)
        parent = previous.relapse_of
    for earlier in history.earlier(episode):
        if earlier.episode_id.startswith(INJURY_RECORD_PREFIX):
            continue
        span = (earlier.started_on, earlier.ended_on)
        for _ in walk(
            earlier,
            span,
            history,
            rules,
            inps,
            chain_days=chain_days if earlier.episode_id in ancestors else None,
        ):
            pass
    head = episode.before(first)
    if head is not None:
        span = (head.started_on, head.ended_on)
        for _ in walk(episode, span, history, rules, inps):
            pass
    return inps
