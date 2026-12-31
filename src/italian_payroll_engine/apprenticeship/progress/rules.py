"""Which half of the apprenticeship an apprentice is in."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipUnderClassification,
)
from italian_payroll_engine.apprenticeship.selection.rules import select_track
from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["in_second_half", "request_half"]

#: The programmes paid on the hours of training, not by a level.
_DUAL = frozenset({
    ApprenticeshipProgramme.FIRST_LEVEL,
    ApprenticeshipProgramme.THIRD_LEVEL,
})


def in_second_half(
    ccnl: CCNL,
    level_code: str,
    contract: Apprentice,
    category: WorkerCategory | None = None,
) -> bool | None:
    """Return whether the apprentice has served half the apprenticeship.

    The length is the ``training_months`` of the under-classification track
    (Commercio art. 53), else where its last period starts: the destination
    level.

    Returns:
        ``True`` from half the length on, ``False`` before it; ``None`` for
        a track that is not an under-classification.
    """
    track = select_track(ccnl, ccnl.level_by_code(level_code), contract, category)
    if not isinstance(track, ApprenticeshipUnderClassification):
        return None
    length = track.training_months or max(p.months_from for p in track.periods)
    return contract.months_elapsed * 2 >= length


def request_half(ccnl: CCNL, request: PeriodCalculationRequest) -> bool | None:
    """Return the half of the apprenticeship of the worker of ``request``.

    Returns:
        :func:`in_second_half` for a professionalising apprentice; ``None``
        for any other contract, and for a first- or third-level one, paid
        on the hours of training.
    """
    contract = request.contract_type
    if not isinstance(contract, Apprentice) or contract.programme in _DUAL:
        return None
    return in_second_half(ccnl, request.level_code, contract, request.category)
