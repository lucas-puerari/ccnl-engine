"""The days of sickness a fixed-term contract pays, and who pays them.

D.L. 463/1983 art. 5: no more days than those of work in the 12 months before
the episode (c. 1), 30 a year when they were 30 or fewer (c. 3), INPS paying
directly the days past those with the employer (c. 5).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.agricultural import rules as agricultural
from italian_payroll_engine.sickness.day.annual.rules import InpsDays, take
from italian_payroll_engine.sickness.window.rules import window_start

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["FixedTermLimit", "fixed_term_limit", "paid_by_inps"]


@dataclass(frozen=True)
class FixedTermLimit:
    """Days of an episode a fixed-term contract pays (D.L. 463/1983 art. 5).

    Attributes:
        days: Days of the episode paid at most (c. 1); ``None`` under c. 3.
        direct_after: Episode day after which INPS pays its share directly
            (c. 3 and c. 5); ``None`` when the employer advances every day.
        short_days: Days of the calendar year of c. 3.
        since: First day of the sickness without a break.
    """

    days: int | None
    direct_after: int | None
    short_days: int
    since: date

    def allows(self, index: int, day: date, inps: InpsDays) -> bool:
        """Tell whether the contract pays day ``index`` of the episode.

        The days of c. 1 are those of the episode, which a new year does not
        start again (INPS circ. 160/1983); those of c. 3 are of the calendar
        year, and a sickness that goes on into the next one has them once
        ("corrisposta, parimenti, nel limite massimo di trenta giorni").

        Returns:
            Whether the day is within the days of the contract.
        """
        if self.days is not None:
            return index <= self.days
        room = take(inps.short_term, day, self.short_days)
        return room and (day - self.since).days < self.short_days


def fixed_term_limit(
    episode: SicknessEpisode, rules: SickPayRules, since: date
) -> FixedTermLimit | agricultural.AgriculturalLimit | None:
    """Return the limit of a fixed-term episode, ``None`` without one.

    Args:
        episode: The sickness of the fixed-term worker.
        rules: The INPS and CCNL rules.
        since: First day of the sickness without a break.

    Returns:
        INPS paying directly where the regime says so (in the elenchi days);
        else the days with this employer in the 12 months before the episode;
        ``None`` for an open-ended contract or the days of work not stated.
    """
    worked, statute = episode.prior_worked_days, rules.inps.fixed_term
    if not rules.fixed_term or statute is None:
        return None
    short = statute.short_work_days
    if statute.paid_directly:
        listed = agricultural.agricultural_limit(
            episode.agricultural_days, rules.inps, episode.started_on.year
        )
        return listed or FixedTermLimit(rules.inps.annual_max_days, 0, short, since)
    if worked is None:
        return None
    if worked <= short:
        return FixedTermLimit(None, 0, short, since)
    hired = rules.worker.hired_on
    start = episode.started_on
    if hired is None:
        return FixedTermLimit(worked, None, short, since)
    year_before = window_start(start - timedelta(days=1), 1)
    employed = (start - max(hired, year_before)).days
    return FixedTermLimit(worked, max(employed, 0), short, since)


def paid_by_inps(
    index: int,
    rules: SickPayRules,
    limit: FixedTermLimit | agricultural.AgriculturalLimit | None,
) -> bool:
    """Return whether INPS pays the indemnity of day ``index`` to the worker.

    Returns:
        ``True`` for a seasonal worker the employer does not advance it to, and
        past the days it advances to another fixed-term worker.
    """
    after = None if limit is None else limit.direct_after
    return rules.seasonal_direct is True or (after is not None and index > after)
