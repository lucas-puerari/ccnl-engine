"""The cap of the fine for an unjustified absence of some days."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.personal_withholding.fine.models import FineCap

if TYPE_CHECKING:
    from italian_payroll_engine.personal_withholding.fine.absence.models import (
        AbsenceFineCap,
    )

__all__ = ["absence_cap"]


def absence_cap(clause: AbsenceFineCap, level: str, days: int) -> FineCap | None:
    """Return the cap of the fine for ``days`` of unjustified absence.

    Returns:
        The share of the band times the days, as a share of one day of pay;
        ``None`` past the last band.
    """
    band = next((b for b in clause.bands if days <= b.days_to), None)
    if band is None:
        return None
    return FineCap(
        levels=(level,),
        daily_share=band.share * days,
        unjustified_absence=True,
        provenance=clause.provenance,
    )
