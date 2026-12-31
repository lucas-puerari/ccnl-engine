"""The promotion in force on each level a worker moves through.

A worker put on the duties of a higher level for some days goes back to the
level of the contract.  The return is no promotion: the increments are again
those of that level, matured on their dates at its amounts, with the promotion
that was in force on it before, if any.  A CCNL that keeps the increments at the
amounts of the level left (:class:`~italian_payroll_engine.seniority.definitions.models.
PromotionRepricing`) would else pay those of the higher level from the return on.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.seniority.promotion.inputs import SeniorityPromotion

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.seniority.inputs import SeniorityFact

__all__ = ["LevelTrail", "before_promotion", "moved", "trail_of", "with_promotion"]

#: The levels a worker came up through, the one in force last, each with the
#: promotion in force on it.
type LevelTrail = tuple[tuple[str, SeniorityPromotion | None], ...]


def trail_of(level: str, promotion: SeniorityPromotion | None) -> LevelTrail:
    """Return the trail of a worker of ``level`` with a stated ``promotion``.

    Returns:
        The levels the promotion and the earlier ones left, then ``level``;
        ``level`` alone without a promotion.
    """
    here = (level, promotion)
    if promotion is None:
        return (here,)
    return (*trail_of(promotion.from_level, promotion.earlier), here)


def moved(trail: LevelTrail, level: str, day: date) -> LevelTrail:
    """Return ``trail`` after a move to ``level`` on ``day``.

    A move to a level of the trail is the return to it, whatever the levels
    crossed since: a promotion followed by a return for good reads the same.

    Returns:
        The trail cut at ``level`` when it is on it; else with ``level``
        added, promoted on ``day`` from the level in force, whose own
        promotion is the earlier one.
    """
    codes = [code for code, _ in trail]
    if level in codes:
        return trail[: codes.index(level) + 1]
    return (*trail, (level, SeniorityPromotion(day, *trail[-1])))


def with_promotion(
    seniority: SeniorityFact | None, trail: LevelTrail
) -> SeniorityFact | None:
    """Return ``seniority`` with the promotion in force at the end of ``trail``.

    Returns:
        A copy; ``None`` for a seniority that is not stated.
    """
    return None if seniority is None else replace(seniority, promotion=trail[-1][1])


def before_promotion(seniority: SeniorityFact | None) -> SeniorityFact | None:
    """Return ``seniority`` as it was on the level the last promotion left.

    Returns:
        A copy with the earlier promotion, if any; ``seniority`` itself
        without a promotion.
    """
    if seniority is None or seniority.promotion is None:
        return seniority
    return replace(seniority, promotion=seniority.promotion.earlier)
