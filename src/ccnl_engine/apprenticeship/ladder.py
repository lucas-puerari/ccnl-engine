"""The level an apprentice is paid at below the destination, by category."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.compensation.ladder.rules import level_below
from ccnl_engine.errors import MissingRequiredFactError, OutOfScopeError

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.apprenticeship.models import ApprenticeshipUnderClassification
    from ccnl_engine.compensation.models import Level
    from ccnl_engine.employment.category.models import WorkerCategory

__all__ = ["category_ladders", "pay_level"]


def _without(levels: tuple[Level, ...], skipped: tuple[str, ...]) -> tuple[Level, ...]:
    return tuple(lv for lv in levels if lv.code not in skipped)


def category_ladders(
    track: ApprenticeshipUnderClassification,
    levels: tuple[Level, ...],
    destination: Level,
) -> Iterator[tuple[Level, ...]]:
    """Yield the ladder of every category the track counts levels on.

    Yields:
        ``levels`` itself, then ``levels`` without the levels each category
        of ``track.skipped_levels`` does not count, when the destination is
        on it.
    """
    yield levels
    for skipped in track.skipped_levels.values():
        if destination.code not in skipped:
            yield _without(levels, skipped)


def pay_level(
    ccnl: CCNL,
    track: ApprenticeshipUnderClassification,
    destination: Level,
    below: int,
    category: WorkerCategory | None,
) -> Level:
    """Return the level ``below`` ranks under the destination for the category.

    Cooperative agricole art. 24: the impiegati do not count the 5th level,
    so "la progressione dei livelli sarà ad esempio la seguente: 7°-6°-4°,
    6°-4°-3°".  The category is the stated one, else that of the level.

    Returns:
        The level the apprentice is paid at.

    Raises:
        MissingRequiredFactError: When the category is not known and the
            levels it skips would change the level.
        OutOfScopeError: When the category does not count the destination.
    """
    known = category or destination.category
    if known is not None:
        skipped = track.skipped_levels.get(known, ())
        if destination.code in skipped:
            msg = (
                f"level {destination.code!r} of '{ccnl.meta.ccnl_id}' is not a "
                f"destination of the {known} apprentices"
            )
            raise OutOfScopeError(
                msg,
                reason="no_track",
                feature="apprenticeship",
                ruleset=ccnl.meta.ccnl_id,
                remediation="Use a destination level of the worker category.",
            )
        return level_below(_without(ccnl.levels, skipped), destination, below)
    found = {
        level_below(ladder, destination, below).code
        for ladder in category_ladders(track, ccnl.levels, destination)
    }
    if len(found) > 1:
        msg = (
            f"the apprentice of '{ccnl.meta.ccnl_id}' to level {destination.code!r} "
            "is paid at a level that depends on the worker category: state it"
        )
        raise MissingRequiredFactError(
            msg,
            feature="apprenticeship",
            ruleset=ccnl.meta.ccnl_id,
            remediation="State the worker category (operaio or impiegato).",
        )
    return level_below(ccnl.levels, destination, below)
