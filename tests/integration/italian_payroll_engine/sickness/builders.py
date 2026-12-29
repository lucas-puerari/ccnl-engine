"""Sickness episodes and employments for sickness tests.

The figures are those of the bundle for metalmeccanico Federmeccanica level
C3 in the first half of 2026: a monthly base salary of 2158.26 EUR, no
fixed allowance, daily quota ``by_26``; INPS tax sector ``industria``.  The
CCNL (Sez. Quarta Titolo VI Art. 2) pays the first 122, 153 or 214 days of
a treatment chain in full and the later ones at 80%, within a comporto of
183, 274 or 365 days over three years, by seniority band.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import Employment
from italian_payroll_engine.events import InpsSicknessBase, SicknessEpisode
from italian_payroll_engine.inputs import Permanent

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import WorkerCategory

__all__ = [
    "C3_MONTHLY",
    "march_sickness_episode",
    "metalmeccanico_c3",
    "sickness_episode",
]

#: Monthly base salary of metalmeccanico C3 from 1 June 2025 to 31 May 2026.
C3_MONTHLY = Decimal("2158.26")


def sickness_episode(
    episode_id: str,
    started_on: date,
    ended_on: date,
    relapse_of: str | None = None,
    inps_base: InpsSicknessBase | None = None,
) -> SicknessEpisode:
    """Return an episode of the given days.

    Returns:
        The episode.
    """
    return SicknessEpisode(
        episode_id=episode_id,
        started_on=started_on,
        ended_on=ended_on,
        relapse_of=relapse_of,
        inps_base=inps_base,
    )


def march_sickness_episode() -> SicknessEpisode:
    """Return a five-day episode from Monday 9 to Friday 13 March 2026.

    February, the month before, paid 2158.26 over its 24 days Monday to
    Saturday: the INPS daily base of an operaio C3.

    Returns:
        The episode, id ``"2026-03-09"``.
    """
    return sickness_episode(
        "2026-03-09",
        date(2026, 3, 9),
        date(2026, 3, 13),
        inps_base=InpsSicknessBase(C3_MONTHLY, Decimal(0), paid_days=24),
    )


def metalmeccanico_c3(category: WorkerCategory | None) -> Employment:
    """Return a metalmeccanico C3 employment of ``category``.

    Returns:
        The employment; ``None`` leaves the category to the level, which
        does not fix it.
    """
    return Employment(
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        category=category,
        contract_type=Permanent(),
    )
