"""Which time-supplement bands a sub-sector and category take.

A band naming sub-sectors applies only to an employer of one of them, a
band naming categories only to a worker of one of them; a run that states
no sub-sector is priced with the main sector, or else with the first
sub-sector the bands name.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.working_time.models import OvertimeBand
    from italian_payroll_engine.working_time.supplement.models import SupplementBand

__all__ = ["band_applies", "stated_subsector"]


def stated_subsector(
    bands: tuple[OvertimeBand | SupplementBand, ...], subsector: str | None
) -> tuple[str | None, bool]:
    """Return the sub-sector the run is priced with, and whether there is a main one.

    A CCNL with rules of its own beside those of its sub-sectors has a main
    sector: a run that states no sub-sector is of it, not of the first one.

    Returns:
        ``subsector`` when stated; else ``None`` for the main sector, or the
        first sub-sector the bands name without one.
    """
    main = any(not b.subsectors for b in bands)
    if subsector is not None or main:
        return subsector, main
    return next((b.subsectors[0] for b in bands if b.subsectors), None), main


def band_applies(
    band: OvertimeBand | SupplementBand,
    subsector: str | None,
    category: WorkerCategory | None,
) -> bool:
    """Return whether ``band`` applies to the sub-sector and category.

    Returns:
        ``True`` when it names neither, or names the stated ones.
    """
    return (not band.subsectors or subsector in band.subsectors) and (
        not band.categories or category in band.categories
    )
