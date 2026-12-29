"""The checks of the notice bands: each ladder grows to one open end."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.employment.period.inputs import (
        DismissalGround,
        TerminationCause,
    )
    from italian_payroll_engine.termination.notice.band.models import NoticeBand

__all__ = ["grows", "ladders"]


def ladders(
    bands: tuple[NoticeBand, ...],
) -> list[
    tuple[
        str,
        TerminationCause,
        WorkerCategory | None,
        tuple[date | None, date | None],
        tuple[DismissalGround, ...],
        tuple[str, ...],
        tuple[int | None, int | None],
        tuple[date | None, date | None],
    ]
]:
    """Return the level, cause, category and band conditions of each ladder.

    Returns:
        The keys in a stable order; a band that names no category joins the
        ladder of every category another band names; each cohort of hires,
        each set of dismissal grounds and of roles, each range of weekly
        hours and each window of acts is a ladder of its own.
    """
    named = {k for b in bands for k in b.categories}
    keys = {
        (level, cause, category, b.cohort, b.grounds, b.roles, b.hours, b.acts)
        for b in bands
        for level in b.levels
        for cause in b.causes
        for category in (b.categories or named or (None,))
    }
    return sorted(keys, key=str)


def grows(ceilings: list[int | None]) -> bool:
    """Return whether the ceilings grow, each once, to one open end.

    Returns:
        ``True`` for distinct growing ceilings closed by a single ``None``.
    """
    bounded = [c for c in ceilings if c is not None]
    return (
        bounded == sorted(set(bounded))
        and ceilings[-1:] == [None]
        and ceilings.count(None) == 1
    )
