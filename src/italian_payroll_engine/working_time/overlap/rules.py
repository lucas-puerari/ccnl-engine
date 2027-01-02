"""Whether two bands of a CCNL can apply to the same worker.

A band naming sub-sectors takes the place of the band of every sub-sector
that pays the same work on the same terms (Turismo Confesercenti art. 394:
the agenzie di viaggio pay night overtime 50% where the other comparti pay
60%): the two do not overlap, and a run of one of those sub-sectors keeps
only the first (:func:`overrides`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from collections.abc import Callable, Hashable, Sequence

    from italian_payroll_engine.working_time.models import OvertimeBand
    from italian_payroll_engine.working_time.supplement.models import SupplementBand

__all__ = [
    "Scoped",
    "bands_overlap",
    "overrides",
    "overtime_terms",
    "remaining",
    "supplement_terms",
]


class Scoped(Protocol):
    """A band restricted by level, sub-sector and worker category."""

    @property
    def levels(self) -> Sequence[object]:
        """Level codes the band is reserved to; empty for every level."""

    @property
    def subsectors(self) -> Sequence[object]:
        """Sub-sectors the band is reserved to; empty for every one."""

    @property
    def categories(self) -> Sequence[object]:
        """Worker categories the band is reserved to; empty for every one."""


def bands_overlap[B: Scoped](
    bands: Sequence[B], terms: Callable[[B], Hashable]
) -> bool:
    """Return whether two of ``bands`` can apply to the same worker.

    Args:
        bands: Bands of one work.
        terms: The terms two bands must share for one to replace the other.

    Returns:
        ``True`` when two bands share a level, a sub-sector and a category,
        a band naming none of one sharing every value, unless one of them
        replaces the other (:func:`overrides`).
    """
    return any(
        not overrides(band, other, terms)
        and not overrides(other, band, terms)
        and _meet(band.subsectors, other.subsectors)
        and _scope_meets(band, other)
        for i, band in enumerate(bands)
        for other in bands[i + 1 :]
    )


def overrides[B: Scoped](band: B, other: B, terms: Callable[[B], Hashable]) -> bool:
    """Return whether ``band`` takes the place of ``other`` in its sub-sectors.

    Args:
        band: A band naming sub-sectors.
        other: A band naming none.
        terms: The terms the two must share.

    Returns:
        ``True`` when ``band`` names sub-sectors and ``other`` none, they
        share a level and a category and ``terms`` are equal.
    """
    return (
        bool(band.subsectors)
        and not other.subsectors
        and _scope_meets(band, other)
        and terms(band) == terms(other)
    )


def remaining[B: Scoped](
    bands: tuple[B, ...], terms: Callable[[B], Hashable]
) -> tuple[B, ...]:
    """Return the bands of a run less those a band of its sub-sector replaces.

    Args:
        bands: The bands of the sub-sector and category of the run.
        terms: The terms a band must share with the one it replaces.

    Returns:
        ``bands`` without each band of every sub-sector that a band of the
        run's sub-sector replaces (:func:`overrides`).
    """
    return tuple(b for b in bands if not any(overrides(o, b, terms) for o in bands))


def overtime_terms(band: OvertimeBand) -> Hashable:
    """Return the terms of an overtime band but its rate and scope.

    Returns:
        The kinds, thresholds, context, role and columns of ``band``.
    """
    return (
        frozenset(band.applies_to_kinds),
        band.hour_threshold_per_day,
        band.daily_count,
        band.hour_threshold_per_week,
        frozenset(band.required_context_kinds),
        band.role,
        band.shift_workers,
        band.after_night_shift,
        band.occasional,
    )


def supplement_terms(band: SupplementBand) -> Hashable:
    """Return the terms of a supplement band but its rate and scope.

    A band that leaves out the workers on shifts and has a rate of its own for
    them covers every worker, as one without the exclusion does (ceramica
    artigianato art. 43: 35% on a Sunday, 10% in a shift in rotation).

    Returns:
        The work, role, service, shift exclusion and addition of ``band``.
    """
    return (
        band.work,
        band.role,
        band.service,
        band.excludes_periodic_shift and band.periodic_shift_rate is None,
        band.added,
    )


def _scope_meets(band: Scoped, other: Scoped) -> bool:
    return _meet(band.levels, other.levels) and _meet(band.categories, other.categories)


def _meet(first: Sequence[object], second: Sequence[object]) -> bool:
    return not first or not second or bool(set(first) & set(second))
