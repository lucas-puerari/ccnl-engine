"""The integration of the sick days past a cap of the calendar year.

Piece of :class:`~ccnl_engine.sickness.cumulation.year.rules.YearTreatment`:
Pulizia artigianato art. 44 (CCNL 18 September 2014, p. 26) integrates the
pay "per la durata massima di 180 giorni nell'anno solare (1° gennaio - 31
dicembre)", the sick days of every episode of the year summed; the comporto
is counted apart.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    from ccnl_engine.sickness.cumulation.rules import CcnlDay
    from ccnl_engine.sickness.integration.models import SicknessRules

__all__ = ["year_capped"]

_NONE = Decimal(0)


def year_capped(
    rules: SicknessRules, year_days: Callable[[], int], day: CcnlDay
) -> CcnlDay:
    """Return ``day`` without integration past the cap of the calendar year.

    Args:
        rules: The CCNL sickness rules of the run.
        year_days: The sick days of the calendar year up to the day, the
            day included; called only when the CCNL has a cap.
        day: The treatment of the day.

    Returns:
        ``day`` itself without a cap or within it; else ``day`` with no
        integration and no carenza, its comporto unchanged.
    """
    cap = rules.integration_year_days
    if cap is None or year_days() <= cap:
        return day
    return replace(day, rate=_NONE, carenza_rate=_NONE)
