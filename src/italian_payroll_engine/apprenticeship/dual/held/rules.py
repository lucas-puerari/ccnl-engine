"""The previous year's rate of a dual apprentice who missed the school objectives.

Accordo interconfederale artigianato 1 febbraio 2018, point 9: "nel caso di
mancato raggiungimento degli obiettivi formativi scolastici, all'apprendista
non spetta, per il successivo anno di apprendistato, l'avanzamento delle
percentuali retributive, ma riceverà anche per il successivo anno di
apprendistato la percentuale retributiva percepita durante l'anno
precedente".
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.apprenticeship.dual.models import DualTrack
    from italian_payroll_engine.employment.apprentice.inputs import Apprentice

__all__ = ["held"]

_FIELD = "Apprentice.advancement_held"
_YEAR = 12


def held(track: DualTrack, apprentice: Apprentice, ccnl: CCNL) -> Apprentice:
    """Return the apprentice as the period of the track reads it.

    Returns:
        ``apprentice`` one year back, in the months of the contract and in
        the school year when stated, when :attr:`Apprentice.advancement_held`;
        ``apprentice`` otherwise.

    Raises:
        InvalidInputError: When the advancement is held on a track without
            the rule, or in the first year, which has no previous rate.
    """
    if not apprentice.advancement_held:
        return apprentice
    if track.school_objectives_hold is None:
        msg = (
            f"track {track.name!r} of '{ccnl.meta.ccnl_id}' sets no rule for "
            "school objectives not met: the rate advances every year"
        )
        raise InvalidInputError(
            msg, field=_FIELD, feature="apprenticeship", ruleset=ccnl.meta.ccnl_id
        )
    if apprentice.months_elapsed < _YEAR or apprentice.school_year == 1:
        msg = "the first year of the apprenticeship has no previous rate to keep"
        raise InvalidInputError(
            msg, field=_FIELD, feature="apprenticeship", ruleset=ccnl.meta.ccnl_id
        )
    school_year = apprentice.school_year
    return replace(
        apprentice,
        months_elapsed=apprentice.months_elapsed - _YEAR,
        school_year=None if school_year is None else school_year - 1,
    )
