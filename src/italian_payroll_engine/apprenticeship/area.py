"""The apprenticeship tracks of the area the apprentice works in."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.apprenticeship.models import ApprenticeshipPercentage
from italian_payroll_engine.errors import MissingRequiredFactError

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.apprenticeship.models import ApprenticeshipTrack
    from italian_payroll_engine.employment.inputs import Apprentice

__all__ = ["of_area"]


def _objective_one(track: ApprenticeshipTrack) -> bool:
    return isinstance(track, ApprenticeshipPercentage) and track.objective_one


def of_area(
    ccnl: CCNL, candidates: list[ApprenticeshipTrack], employment: Apprentice
) -> list[ApprenticeshipTrack]:
    """Keep the tracks of the area the apprentice works in.

    A CCNL with a track of the Objective 1 areas (Calzaturiero 2024 art.
    23) pays it there and its other tracks elsewhere.

    Returns:
        The candidates of the apprentice's area, all of them when none is
        a track of the Objective 1 areas.

    Raises:
        MissingRequiredFactError: When a candidate is a track of the
            Objective 1 areas and the area is not stated.
    """
    if not any(_objective_one(t) for t in candidates):
        return candidates
    area = employment.objective_one_area
    if area is None:
        msg = (
            f"CCNL '{ccnl.meta.ccnl_id}' pays the apprentices of the Objective 1 "
            "areas apart: state Apprentice.objective_one_area"
        )
        raise MissingRequiredFactError(
            msg,
            feature="apprenticeship",
            ruleset=ccnl.meta.ccnl_id,
            remediation="State Apprentice.objective_one_area.",
        )
    return [t for t in candidates if _objective_one(t) is area]
