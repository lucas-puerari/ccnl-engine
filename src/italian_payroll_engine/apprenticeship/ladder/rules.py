"""The level an apprentice is paid at below the destination, by category."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.ladder.rules import level_below
from italian_payroll_engine.errors import MissingRequiredFactError, OutOfScopeError

if TYPE_CHECKING:
    from collections.abc import Iterator

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.apprenticeship.models import (
        ApprenticeshipUnderClassification,
    )
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.category.models import WorkerCategory

__all__ = ["category_ladders", "ladder_level", "pay_level", "track_level"]


def _without(levels: tuple[Level, ...], skipped: tuple[str, ...]) -> tuple[Level, ...]:
    return tuple(lv for lv in levels if lv.code not in skipped)


def ladder_level(
    track: ApprenticeshipUnderClassification, destination: str, below: int
) -> str:
    """Return the level ``below`` ranks under the destination on ``track.ladder``.

    Returns:
        The code of the level.

    Raises:
        ValueError: When the ladder has no such level.
    """
    codes = track.ladder
    rank = codes.index(destination) - below if destination in codes else -1
    if rank < 0:
        msg = f"no level {below} below {destination!r} on the ladder {list(codes)}"
        raise ValueError(msg)
    return codes[rank]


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


def _group_level(
    ccnl: CCNL,
    track: ApprenticeshipUnderClassification,
    destination: Level,
    below: int,
) -> Level:
    """Return the highest level of the group ``below`` groups under the destination.

    Chimica, stesura of 22/9/2012 art. 3 A: "Una categoria inferiore a
    quella di destinazione"; the highest position of that category pays
    its allowances (maintainer decision of 2026-12-07, worker-favourable
    reading).

    Returns:
        The destination itself for ``below`` 0, else that level.

    Raises:
        OutOfScopeError: When the destination's group has no group so far
            below it.
    """
    if below == 0:
        return destination
    groups = track.level_groups
    ranked = sorted(
        (lv for lv in ccnl.levels if lv.code in groups), key=lambda lv: lv.order
    )
    order = list(dict.fromkeys(groups[lv.code] for lv in ranked))
    index = order.index(groups[destination.code]) - below
    if index < 0:
        msg = (
            f"level {destination.code!r} of '{ccnl.meta.ccnl_id}' has no group "
            f"{below} below it for an apprentice"
        )
        raise OutOfScopeError(
            msg,
            reason="no_track",
            feature="apprenticeship",
            ruleset=ccnl.meta.ccnl_id,
            remediation="Use a destination level above the lowest group.",
        )
    return [lv for lv in ranked if groups[lv.code] == order[index]][-1]


def track_level(
    ccnl: CCNL,
    track: ApprenticeshipUnderClassification,
    destination: Level,
    below: int,
    category: WorkerCategory | None,
) -> Level:
    """Return the level a period of ``track`` pays an apprentice at.

    Returns:
        For a track with ``level_groups``, the highest level of the group
        ``below`` groups under the destination's; for one with a ``ladder``,
        the level of it; else :func:`pay_level`.
    """
    if track.ladder:
        return ccnl.level_by_code(ladder_level(track, destination.code, below))
    if track.level_groups:
        return _group_level(ccnl, track, destination, below)
    return pay_level(ccnl, track, destination, below, category)
