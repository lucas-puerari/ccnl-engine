"""Apprentices whose contract is older than the tracks the CCNL pays today.

Edilizia PMI Confapi Aniem, Art. 94 S: "I contratti di apprendistato stipulati
anteriormente a tale data continueranno ad essere disciplinati dal trattamento
economico e normativo precedentemente previsto" (1 April 2024).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.employment.apprentice.inputs import ApprenticeshipProgramme
from italian_payroll_engine.errors import MissingRequiredFactError

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.inputs import Apprentice

__all__ = ["require_cohort"]


def require_cohort(
    ccnl: CCNL, level: Level, apprentice: Apprentice, hired_on: date | None
) -> None:
    """Refuse an apprentice hired under earlier rules who names no track.

    Raises:
        MissingRequiredFactError: When a track of the level pays the
            contracts signed before a date, the hire is before it and
            ``Apprentice.track`` is not stated.
    """
    if apprentice.track is not None or hired_on is None:
        return
    if apprentice.programme in {
        ApprenticeshipProgramme.FIRST_LEVEL,
        ApprenticeshipProgramme.THIRD_LEVEL,
    }:
        # The dual cohort is resolved to the old percentage track by pay selection.
        return
    for track in ccnl.apprenticeship:
        limit = getattr(track, "signed_before", None)
        if (
            limit is not None
            and (getattr(track, "programme", None) in {None, apprentice.programme})
            and hired_on < limit
            and level.code in track.destination_levels
        ):
            msg = (
                f"CCNL '{ccnl.meta.ccnl_id}' pays the apprentices hired before "
                f"{limit.isoformat()} by the earlier rules"
            )
            raise MissingRequiredFactError(
                msg,
                feature="apprenticeship",
                ruleset=ccnl.meta.ccnl_id,
                remediation=f"Set Apprentice.track to {track.name!r}.",
            )
