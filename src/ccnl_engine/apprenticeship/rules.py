"""Apprenticeship track selection and pay chain construction."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.agreement.validity.rules import rule_scope
from ccnl_engine.apprenticeship.area import of_area
from ccnl_engine.apprenticeship.models import (
    ApprenticeshipPercentage,
)
from ccnl_engine.apprenticeship.period import period_index
from ccnl_engine.apprenticeship.stated import levels_below
from ccnl_engine.compensation.element.rules import _allowance_active, _level_chain
from ccnl_engine.compensation.ladder.rules import level_below
from ccnl_engine.errors import OutOfScopeError
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.apprenticeship.models import (
        ApprenticeshipTrack,
        ApprenticeshipUnderClassification,
    )
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.compensation.models import Level
    from ccnl_engine.employment.category.models import WorkerCategory
    from ccnl_engine.employment.inputs import Apprentice

_TWO = Decimal(2)
_ZERO = Decimal(0)

#: Engine limitation of a percentage apprenticeship that reduces an
#: allowance whose ``apprenticeship_pct_relevant`` flag the data leaves at
#: its default.
PCT_UNDECLARED = "apprenticeship_pct_undeclared_components"

#: Variant of the CCNL limitation of a midpoint period whose components the
#: CCNL text read for the ruleset does not settle.
MIDPOINT_VARIANT = "apprenticeship_midpoint_components"


def _eligible_destination_levels(ccnl: CCNL) -> list[str]:
    """Return sorted destination-level codes across all apprenticeship tracks.

    Returns:
        Sorted list of level codes covered by at least one apprenticeship track.
    """
    return sorted({c for t in ccnl.apprenticeship for c in t.destination_levels})


def _select_track(
    ccnl: CCNL, level: Level, employment: Apprentice
) -> ApprenticeshipTrack:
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
    candidates = of_area(ccnl, ccnl.apprenticeship_tracks_for(level.code), employment)
    if len(candidates) == 1:
        return candidates[0]
    if not candidates:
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


def _percentage_track_chain(
    ccnl: CCNL,
    level: Level,
    track: ApprenticeshipPercentage,
    period_index: int,
    count: int,
    roles: frozenset[str],
    as_of: date,
    *,
    worker_category: WorkerCategory | None,
    seniority_months: int | None,
) -> tuple[MonthlyPayChain, Decimal, None]:
    """Build the pay chain for a percentage-based apprenticeship track.

    The chain records :data:`PCT_UNDECLARED` when one of its allowances
    leaves ``apprenticeship_pct_relevant`` at its default: the engine
    reduces it, but whether the CCNL does was not sourced.

    Returns:
        A tuple of (chain, apprenticeship_pct, None).
    """
    reference = (
        ccnl.level_by_code(track.reference_level)
        if track.reference_level is not None
        else level
    )
    chain = _level_chain(
        ccnl,
        reference,
        count,
        roles,
        as_of,
        worker_category=worker_category,
        is_apprentice=True,
        seniority_months=seniority_months,
    )
    if any(not a.apprenticeship_pct_declared for a, _ in chain.allowances):
        chain = replace(chain, limitations=(*chain.limitations, PCT_UNDECLARED))
    return chain, track.periods[period_index].percentage, None


def _underclass_track_chain(
    ccnl: CCNL,
    level: Level,
    track: ApprenticeshipUnderClassification,
    period_index: int,
    below: int,
    count: int,
    roles: frozenset[str],
    as_of: date,
    *,
    worker_category: WorkerCategory | None,
    seniority_months: int | None,
) -> tuple[MonthlyPayChain, None, str]:
    """Build the pay chain for an under-classification apprenticeship track.

    Returns:
        A tuple of (chain, None, pay_level_code).
    """
    period = track.periods[period_index]
    pay_level = level_below(ccnl.levels, level, below)
    chain = _level_chain(
        ccnl,
        pay_level,
        count,
        roles,
        as_of,
        worker_category=worker_category,
        is_apprentice=True,
        seniority_months=seniority_months,
    )
    if period.midpoint_to_destination:
        chain = _midpoint_chain(chain, ccnl, level, roles, as_of, seniority_months)
    return chain, None, pay_level.code


def _midpoint_chain(
    chain: MonthlyPayChain,
    ccnl: CCNL,
    destination: Level,
    roles: frozenset[str],
    as_of: date,
    seniority_months: int | None,
) -> MonthlyPayChain:
    """Pay the mean of the pay-level and destination-level monthly pay.

    The midpoint covers the whole monthly pay of the two levels: base
    salary and every active fixed allowance.  CCNL Aziende Termali
    Federterme 2024, Art. 13 lett. g: the pay of the lower level
    "maggiorato di un importo pari al 50% del differenziale previsto tra
    il 5° e il 6° livello".  An allowance of one level only counts as
    zero on the other.  Each allowance is averaged and rounded to the
    cent; the base takes the rest of the rounded mean of the totals, so
    the chain adds up to the CCNL amount.  The seniority stays the
    apprentice amount.  The run records the CCNL limitation of
    :data:`MIDPOINT_VARIANT` only when the CCNL declares it because its
    text leaves the components open; verified components need no limitation.

    Returns:
        The chain with every pay component averaged.
    """
    with rule_scope(feature="base_salary"):
        dest_base = destination.base_salary.value_at(as_of)
        dest = {
            a.code: (a, a.monthly.value_at(as_of))
            for a in destination.fixed_allowances
            if _allowance_active(a, roles, seniority_months, as_of)
        }
    own = {a.code for a, _ in chain.allowances}
    averaged = (
        *(
            (a, money((v + dest[a.code][1] if a.code in dest else v) / _TWO))
            for a, v in chain.allowances
        ),
        *((a, money(v / _TWO)) for a, v in dest.values() if a.code not in own),
    )
    dest_total = dest_base + sum((v for _, v in dest.values()), _ZERO)
    total = money((chain.base + chain.allowances_total + dest_total) / _TWO)
    midpoint_limitations = tuple(
        f"{ccnl.meta.ccnl_id}/{MIDPOINT_VARIANT}"
        for note in ccnl.coverage.notes
        if note.limitation and note.limitation.variant == MIDPOINT_VARIANT
    )
    return replace(
        chain,
        base=total - sum((v for _, v in averaged), _ZERO),
        allowances=averaged,
        limitations=(*chain.limitations, *midpoint_limitations),
    )


def _apprentice_chain(
    ccnl: CCNL,
    level: Level,
    employment: Apprentice,
    count: int,
    roles: frozenset[str],
    as_of: date,
    *,
    worker_category: WorkerCategory | None = None,
    seniority_months: int | None = None,
) -> tuple[MonthlyPayChain, Decimal | None, str | None]:
    track = _select_track(ccnl, level, employment)
    index = period_index(ccnl, track, employment)
    if isinstance(track, ApprenticeshipPercentage):
        return _percentage_track_chain(
            ccnl,
            level,
            track,
            index,
            count,
            roles,
            as_of,
            worker_category=worker_category,
            seniority_months=seniority_months,
        )
    chain, pct, code = _underclass_track_chain(
        ccnl,
        level,
        track,
        index,
        levels_below(track, index, employment),
        count,
        roles,
        as_of,
        worker_category=worker_category,
        seniority_months=seniority_months,
    )
    return chain, pct, code


def apprentice_pay_level(ccnl: CCNL, level_code: str, employment: Apprentice) -> str:
    """Return the level an apprentice to ``level_code`` is paid at.

    An under-classification track pays the level its period sets below
    the destination (Terziario Confesercenti art. 53: "2 livelli inferiori
    [...] per la prima metà del periodo di apprendistato"); a percentage
    track pays a share of the destination, which stays the level.

    Returns:
        The code of the level of the period the apprentice is in.
    """
    level = ccnl.level_by_code(level_code)
    track = _select_track(ccnl, level, employment)
    if isinstance(track, ApprenticeshipPercentage):
        return level_code
    below = levels_below(track, period_index(ccnl, track, employment), employment)
    return level_below(ccnl.levels, level, below).code
