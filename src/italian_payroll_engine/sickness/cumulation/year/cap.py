"""The integration of the sick days past a cap of the calendar year.

Piece of :class:`~italian_payroll_engine.sickness.cumulation.year.rules.YearTreatment`:
Pulizia artigianato art. 44 (CCNL 18 September 2014, p. 26) integrates the
pay "per la durata massima di 180 giorni nell'anno solare (1° gennaio - 31
dicembre)", the sick days of every episode of the year summed; the comporto
is counted apart.  CED apprentices (accordo of 2012, art. 17) cap the days
without a hospital stay: the days of a stay count for nothing and keep the
integration.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.comporto.rules import hospital_days

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
    from italian_payroll_engine.sickness.integration.models import SicknessRules
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["year_capped"]

_NONE = Decimal(0)


def year_capped(
    rules: SicknessRules,
    year_days: Callable[[], int],
    day: CcnlDay,
    episodes: tuple[SicknessEpisode, ...] = (),
    today: date | None = None,
) -> CcnlDay:
    """Return ``day`` without integration past the cap of the calendar year.

    Args:
        rules: The CCNL sickness rules of the run.
        year_days: The sick days of the calendar year up to the day, the
            day included; called only when the CCNL has a cap.
        day: The treatment of the day.
        episodes: The episodes of the year, read for their hospital stays
            when the cap leaves them out.
        today: The date of the day, needed to read the stays.

    Returns:
        ``day`` itself without a cap, within it, or in a hospital stay the
        cap leaves out; else ``day`` with no integration and no carenza, its
        comporto unchanged.
    """
    cap = rules.integration_year_days
    if cap is None:
        return day
    left_out = 0
    if rules.integration_year_hospital_exempt and today is not None:
        if any(hospital_days(e, today, today) for e in episodes):
            return day
        first = date(today.year, 1, 1)
        left_out = sum(hospital_days(e, first, today) for e in episodes)
    if year_days() - left_out <= cap:
        return day
    return replace(day, rate=_NONE, carenza_rate=_NONE)
