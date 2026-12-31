"""Apprenticeship track selection and pay chain construction."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.apprenticeship.ladder.rules import track_level
from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipPercentage,
)
from italian_payroll_engine.apprenticeship.period.rules import period_index
from italian_payroll_engine.apprenticeship.selection.rules import select_track
from italian_payroll_engine.apprenticeship.stated.rules import levels_below
from italian_payroll_engine.compensation.element.rules import (
    _allowance_active,
    _level_chain,
)
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.apprenticeship.models import (
        ApprenticeshipUnderClassification,
    )
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.employment.inputs import Apprentice

_TWO = Decimal(2)
_ZERO = Decimal(0)

#: Variant of the CCNL limitation of a midpoint period whose components the
#: CCNL text read for the ruleset does not settle.
MIDPOINT_VARIANT = "apprenticeship_midpoint_components"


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

    Every bundled percentage track declares whether the percentage reduces
    each allowance of its levels (``apprenticeship_pct_relevant``); an
    allowance in the track's ``whole_elements`` is paid whole.  The period of
    100% follows the training: it pays the destination level, whatever the
    reference level of the percentages.

    Returns:
        A tuple of (chain, apprenticeship_pct, None).
    """
    percentage = track.periods[period_index].percentage
    trained = percentage == 1
    code = level.code if trained else (track.reference_level or level.code)
    chain = _level_chain(
        ccnl,
        ccnl.level_by_code(code),
        count,
        roles,
        as_of,
        worker_category=worker_category,
        is_apprentice=True,
        seniority_months=seniority_months,
    )
    whole = track.whole_elements
    if whole:
        chain = replace(
            chain,
            allowances=tuple(
                (a.model_copy(update={"apprenticeship_pct_relevant": False}), v)
                if a.code in whole
                else (a, v)
                for a, v in chain.allowances
            ),
        )
    return chain, percentage, None


def _without(level: Level, codes: tuple[str, ...]) -> Level:
    """Return ``level`` without the allowances an apprentice is not owed.

    They leave before their amounts are read: one with no value yet does not
    stop the run of a worker it is not paid to.

    Returns:
        The level itself when none of its allowances is in ``codes``.
    """
    kept = tuple(a for a in level.fixed_allowances if a.code not in codes)
    if len(kept) == len(level.fixed_allowances):
        return level
    return level.model_copy(update={"fixed_allowances": kept})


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
) -> tuple[MonthlyPayChain, Decimal | None, str]:
    """Build the pay chain for an under-classification apprenticeship track.

    The level is counted on the ladder of the worker's category, or by
    groups of levels (:func:`track_level`); a track with
    ``minimum_by_group`` pays the minimo of the level's group as its base
    (Chimica: "Minimo contrattuale senza I.P.O."), the allowances of the
    level kept but the ``excluded_elements`` of the track.

    Returns:
        A tuple of (chain, the period's percentage, pay_level_code).
    """
    period = track.periods[period_index]
    paid = track_level(ccnl, track, level, below, worker_category)
    paid = _without(paid, track.excluded_elements)
    chain = _level_chain(
        ccnl,
        paid,
        count,
        roles,
        as_of,
        worker_category=worker_category,
        is_apprentice=True,
        seniority_months=seniority_months,
    )
    if track.minimum_by_group:
        with rule_scope(feature="base_salary"):
            minimum = track.minimum_by_group[track.level_groups[paid.code]]
            chain = replace(chain, base=minimum.value_at(as_of))
    if period.midpoint_to_destination:
        whole = _without(level, track.excluded_elements)
        chain = _midpoint_chain(chain, ccnl, whole, roles, as_of, seniority_months)
    return chain, period.percentage, paid.code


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
    track = select_track(ccnl, level, employment, worker_category)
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


def apprentice_pay_level(
    ccnl: CCNL,
    level_code: str,
    employment: Apprentice,
    category: WorkerCategory | None = None,
) -> str:
    """Return the level an apprentice to ``level_code`` is paid at.

    An under-classification track pays the level its period sets below
    the destination (Terziario Confesercenti art. 53: "2 livelli inferiori
    [...] per la prima metà del periodo di apprendistato"); a percentage
    track pays a share of the destination, which stays the level.

    Returns:
        The code of the level of the period the apprentice is in.
    """
    level = ccnl.level_by_code(level_code)
    track = select_track(ccnl, level, employment, category)
    if isinstance(track, ApprenticeshipPercentage):
        return level_code
    below = levels_below(track, period_index(ccnl, track, employment), employment)
    return track_level(ccnl, track, level, below, category).code
