"""The apprenticeship tracks of the apprentice's contract term and category."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.apprenticeship.area import of_area
from ccnl_engine.errors import MissingRequiredFactError, OutOfScopeError

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.apprenticeship.models import ApprenticeshipTrack
    from ccnl_engine.compensation.models import Level
    from ccnl_engine.employment.category.models import WorkerCategory
    from ccnl_engine.employment.inputs import Apprentice

__all__ = ["of_contract", "select_track"]


def _seasonal(track: ApprenticeshipTrack) -> bool:
    return bool(getattr(track, "seasonal", False))


def _categories(track: ApprenticeshipTrack) -> tuple[WorkerCategory, ...]:
    return tuple(getattr(track, "categories", ()))


def of_contract(
    ccnl: CCNL,
    candidates: list[ApprenticeshipTrack],
    employment: Apprentice,
    category: WorkerCategory | None,
) -> list[ApprenticeshipTrack]:
    """Keep the tracks of the apprentice's term and category.

    A CCNL with a track of the seasonal cycles (Cooperative agricole art.
    24: "più rapporti a tempo determinato") pays it to a fixed-term
    apprentice and its other tracks to a permanent one.  A track limited to
    some categories pays only their apprentices (seasonal cycles: "operai
    [...] dal 3° al 5° e per gli impiegati per i livelli dal 1° al 4°").

    Returns:
        The candidates of the apprentice's term and category.

    Raises:
        MissingRequiredFactError: When the category is not stated and more
            than one candidate is left, which the category would tell apart.
    """
    if any(_seasonal(t) for t in ccnl.apprenticeship):
        candidates = [t for t in candidates if _seasonal(t) is employment.fixed_term]
    if category is not None:
        return [t for t in candidates if category in (_categories(t) or (category,))]
    if len(candidates) > 1 and any(_categories(t) for t in candidates):
        msg = (
            f"the apprenticeship tracks of '{ccnl.meta.ccnl_id}' differ by worker "
            "category: state the category of the worker"
        )
        raise MissingRequiredFactError(
            msg,
            feature="apprenticeship",
            ruleset=ccnl.meta.ccnl_id,
            remediation="State the worker category (operaio or impiegato).",
        )
    return candidates


def _eligible_destination_levels(ccnl: CCNL) -> list[str]:
    """Return sorted destination-level codes across all apprenticeship tracks.

    Returns:
        Sorted list of level codes covered by at least one apprenticeship track.
    """
    return sorted({c for t in ccnl.apprenticeship for c in t.destination_levels})


def select_track(
    ccnl: CCNL,
    level: Level,
    employment: Apprentice,
    category: WorkerCategory | None = None,
) -> ApprenticeshipTrack:
    """Return the track the apprentice to ``level`` is paid by.

    A named track must cover the level; otherwise the one track of the
    level, the apprentice's area, contract term and category, leaving out
    the tracks paid only when named.

    Returns:
        The track.

    Raises:
        OutOfScopeError: When the named track does not cover the level, no
            track does, or several do.
    """
    if employment.track is not None:
        track = ccnl.apprenticeship_track_named(employment.track)
        if level.code not in track.destination_levels:
            msg = (
                f"apprenticeship track {track.name!r} does not cover destination "
                f"level {level.code!r} (covers {track.destination_levels})"
            )
            remediation = (
                f"Choose a track whose destination_levels includes {level.code!r}."
            )
            raise OutOfScopeError(
                msg,
                reason="no_track",
                feature="apprenticeship",
                ruleset=ccnl.meta.ccnl_id,
                remediation=remediation,
            )
        return track
    unnamed = [
        t
        for t in ccnl.apprenticeship_tracks_for(level.code)
        if not getattr(t, "named_only", False)
    ]
    candidates = of_area(ccnl, unnamed, employment)
    candidates = of_contract(ccnl, candidates, employment, category)
    if len(candidates) == 1:
        return candidates[0]
    if not candidates:
        _reject_unsourced(ccnl, level.code)
        eligible = _eligible_destination_levels(ccnl)
        msg = (
            f"CCNL '{ccnl.meta.ccnl_id}' has no apprenticeship track for destination "
            f"level {level.code!r} (eligible destination levels: {eligible})"
        )
        raise OutOfScopeError(
            msg,
            reason="no_track",
            feature="apprenticeship",
            ruleset=ccnl.meta.ccnl_id,
            remediation=(
                "Use a level code listed in eligible_destination_levels, "
                "or use a standard (non-apprenticeship) contract type."
            ),
        )
    names = [t.name for t in candidates]
    msg = (
        f"destination level {level.code!r} is covered by several apprenticeship "
        f"tracks {names}; set Apprentice.track to choose one"
    )
    remediation = f"Set Apprentice.track to one of: {names}."
    raise OutOfScopeError(
        msg,
        reason="ambiguous_track",
        feature="apprenticeship",
        ruleset=ccnl.meta.ccnl_id,
        remediation=remediation,
    )


def _reject_unsourced(ccnl: CCNL, level_code: str) -> None:
    """Refuse a destination the CCNL admits but whose pay is not sourced.

    Raises:
        OutOfScopeError: With reason ``schedule_not_sourced`` and the data
            to acquire, when the CCNL lists ``level_code`` among its
            unsourced destinations.
    """
    for entry in ccnl.parameters.apprenticeship_unsourced:
        if level_code in entry.levels:
            location = entry.provenance.location
            clause = "" if location is None else f" ({location.section})"
            msg = (
                f"CCNL '{ccnl.meta.ccnl_id}' admits destination level "
                f"{level_code!r}{clause}, but its apprenticeship pay is not "
                f"sourced: {entry.missing}"
            )
            raise OutOfScopeError(
                msg,
                reason="schedule_not_sourced",
                feature="apprenticeship",
                ruleset=ccnl.meta.ccnl_id,
                remediation=f"Acquire the missing data: {entry.missing}",
            )
