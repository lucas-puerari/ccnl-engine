"""The hospital days of an episode and the statutory pay past the comporto.

Pieces of :class:`~ccnl_engine.sickness.cumulation.year.rules.YearTreatment`:
the days of the stated hospital stays a window may leave out, and the
treatment of R.D.L. 1825/1924 the last illness keeps past a summed comporto
(ABI Art. 66 c. 3, :class:`~ccnl_engine.sickness.comporto.minimum.LastPeriodMinimum`).
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ccnl_engine.sickness.cumulation.rules import CcnlDay

if TYPE_CHECKING:
    from ccnl_engine.sickness.integration.models import SicknessRules
    from ccnl_engine.sickness.models import SicknessEpisode

__all__ = ["hospital_days", "last_period"]


def hospital_days(episode: SicknessEpisode, first: date, last: date) -> int:
    """Return the hospital days of ``episode`` from ``first`` to ``last``.

    Returns:
        The days of its stated stays within the span, zero without stays.
    """
    return sum(
        max(0, (min(end, last) - max(start, first)).days + 1)
        for start, end in episode.hospital_stays or ()
    )


def last_period(rules: SicknessRules, months: int, index: int, day: CcnlDay) -> CcnlDay:
    """Return ``day`` with the statutory pay of the last illness, if owed.

    A day past a comporto summed over ``comporto_windows`` within the
    statutory days of the illness is paid their rate: the worker's
    aspettativa of c. 12 keeps the job without lengthening the comporto.

    Args:
        rules: The CCNL sickness rules of the run.
        months: Completed months of seniority on the first day of the illness.
        index: Day of the illness and the relapses it continues.
        day: The treatment of the day by the comporto.

    Returns:
        ``day`` itself within the comporto, without the statutory rule or
        windows, or past the statutory days; else a day kept at their rate.
    """
    minimum = rules.last_period_minimum
    if not day.beyond_comporto or minimum is None or not rules.comporto_windows:
        return day
    rate = minimum.rate(months, index)
    if rate is None:
        return day
    return CcnlDay(beyond_comporto=False, rate=rate, carenza_rate=rate)
