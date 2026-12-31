"""The levels below the destination an apprentice is paid at."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.apprenticeship.models import (
        ApprenticeshipUnderClassification,
    )
    from italian_payroll_engine.employment.inputs import Apprentice

__all__ = ["levels_below"]


def levels_below(
    track: ApprenticeshipUnderClassification, index: int, employment: Apprentice
) -> int:
    """Return the levels below the destination of period ``index``.

    Returns:
        The ``levels_below`` of the period; for a track the hiring contract
        states, the apprentice's, capped at the period's (Gomma Plastica art.
        2 c. 8: those classified at level I for H or G "passeranno comunque
        al livello H dopo 12 mesi").

    Raises:
        InvalidInputError: When the track is stated by the contract and the
            apprentice does not state ``levels_below``.
    """
    most = track.periods[index].levels_below
    if not track.stated_by_contract:
        return most
    if employment.levels_below is None:
        msg = (
            f"apprenticeship track {track.name!r} leaves the level to the hiring "
            "contract: state Apprentice.levels_below"
        )
        raise InvalidInputError(
            msg, field="Apprentice.levels_below", feature="base_salary"
        )
    return min(employment.levels_below, most)
