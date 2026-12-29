"""Count the short absences a second time."""

from __future__ import annotations

from itertools import starmap
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable
    from datetime import date

    from italian_payroll_engine.sickness.cumulation.doubling.models import (
        ShortAbsenceDoubling,
    )
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["doubled_window_days"]


def _short(rule: ShortAbsenceDoubling, episode: SicknessEpisode) -> bool:
    exempt = episode.hospital_stays or episode.excluded_comporto_days
    return episode.days <= rule.max_days and not exempt


def doubled_window_days(
    rule: ShortAbsenceDoubling | None,
    episodes: Iterable[SicknessEpisode],
    first: date,
    last: date,
    days: Callable[[date, date], int] | None = None,
) -> int:
    """Return the sick days from ``first`` to ``last`` the counts add once more.

    Returns:
        The days within the window of each short absence after the first
        ``exempt_events`` of it, in start order, measured by ``days``
        when given; zero without the rule.
    """
    if rule is None:
        return 0
    short = [
        span
        for episode in sorted(episodes, key=lambda e: e.started_on)
        if _short(rule, episode) and (span := episode.within(first, last)) is not None
    ]
    counted = short[rule.exempt_events :]
    if days is not None:
        return sum(starmap(days, counted))
    return sum((end - start).days + 1 for start, end in counted)
