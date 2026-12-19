"""The overtime bands of a normal week longer than the CCNL's.

Laterizi art. 68 (CCNL 12 February 2020, PDF pp. 70-71): the discontinuous
worker, whose normal week reaches 50 hours, is paid "con la maggiorazione
del 27%" for the hours "oltre le 50 e fino alle 60 settimanali" and of 30%
beyond 60, in place of the 27% to 48 hours and 30% beyond of art. 67.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ccnl_engine.working_time.models import OvertimeBand

__all__ = ["long_week_bands"]


def long_week_bands(
    bands: tuple[OvertimeBand, ...], long_week: tuple[OvertimeBand, ...]
) -> tuple[OvertimeBand, ...]:
    """Return ``bands`` with those of a longer week in place of theirs.

    Returns:
        The bands no band of ``long_week`` replaces, sharing a work kind and
        a category with it (a band of no category has every one), followed
        by ``long_week``.
    """

    def replaced(band: OvertimeBand) -> bool:
        return any(
            set(band.applies_to_kinds) & set(other.applies_to_kinds)
            and (
                not band.categories
                or not other.categories
                or bool(set(band.categories) & set(other.categories))
            )
            for other in long_week
        )

    return (*(b for b in bands if not replaced(b)), *long_week)
