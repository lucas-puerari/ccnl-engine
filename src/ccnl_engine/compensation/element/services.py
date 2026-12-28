"""Monthly pay chain of a run: level or apprentice chain, part-time scaling."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.agreement.validity.rules import rule_scope
from ccnl_engine.apprenticeship.completion import completed_contract
from ccnl_engine.apprenticeship.dual.rules import dual_chain
from ccnl_engine.apprenticeship.models import ApprenticeshipPercentage
from ccnl_engine.apprenticeship.rules import _apprentice_chain
from ccnl_engine.compensation.element.rules import _level_chain
from ccnl_engine.compensation.element.seniority_helpers import (
    _cohort_rules,
    _reprices_on_promotion,
    _seniority_count,
)
from ccnl_engine.compensation.element.supplement.rules import apprentice_supplements
from ccnl_engine.compensation.element.types import ApprenticeshipScaling
from ccnl_engine.compensation.entry.rules import entry_level
from ccnl_engine.compensation.entry.transition import (
    require_preserved_seniority,
    transitioned_level,
)
from ccnl_engine.employment.apprentice.inputs import ApprenticeshipProgramme
from ccnl_engine.employment.inputs import Apprentice, FixedTerm, Permanent
from ccnl_engine.errors import InvalidInputError, MissingRequiredFactError
from ccnl_engine.seniority.cadence.rules import months_before_change
from ccnl_engine.seniority.repricing.rules import (
    earned_seniority,
    promoted_seniority,
)
from ccnl_engine.seniority.rules import term_excluded

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.compensation.models import Level
    from ccnl_engine.employment.category.models import WorkerCategory
    from ccnl_engine.seniority.inputs import SeniorityFact

_DUAL = frozenset({
    ApprenticeshipProgramme.FIRST_LEVEL,
    ApprenticeshipProgramme.THIRD_LEVEL,
})


#: Variant of the CCNL limitation a part-time scaling of the pay traverses.
PART_TIME_VARIANT = "part_time_scaling"


def _part_time(
    ccnl: CCNL,
    chain: MonthlyPayChain,
    weekly_hours: Decimal | None,
    full_time_weekly_hours: Decimal | None,
) -> MonthlyPayChain:
    """Scale ``chain`` to the part-time ratio of the weekly hours.

    A regime with ``flat_pay_max_weekly_hours`` pays the chain in full up to
    that ceiling.  A scaled chain records the :data:`PART_TIME_VARIANT`
    path of its CCNL, which a CCNL whose text gives no proportioning rule
    declares as a limitation.

    Returns:
        ``chain`` unchanged unless ``weekly_hours < full_time_weekly_hours``.

    Raises:
        InvalidInputError: When the weekly hours exceed the ceiling of a
            flat-pay regime.
    """
    ceiling = ccnl.parameters.flat_pay_max_weekly_hours
    if ceiling is not None:
        if weekly_hours is not None and weekly_hours > ceiling:
            msg = (
                f"CCNL {ccnl.meta.ccnl_id} pays its minimum up to {ceiling} "
                f"weekly hours; the employment states {weekly_hours}"
            )
            raise InvalidInputError(
                msg, field="Employment.weekly_hours", feature="employment_facts"
            )
        return chain
    # Both values are positive: WeeklyHours validates them on construction.
    if (
        full_time_weekly_hours is not None
        and weekly_hours is not None
        and weekly_hours < full_time_weekly_hours
    ):
        scaled = chain.scaled_for_part_time(weekly_hours / full_time_weekly_hours)
        path = f"{ccnl.meta.ccnl_id}/{PART_TIME_VARIANT}"
        return replace(scaled, limitations=(*scaled.limitations, path))
    return chain


def _resolve_chain(
    ccnl: CCNL,
    level: Level,
    contract_type: Permanent | FixedTerm | Apprentice,
    as_of: date,
    *,
    seniority_months: int | None = None,
    increment_months: int | None = None,
    roles: frozenset[str] = frozenset(),
    worker_category: WorkerCategory | None = None,
    weekly_hours: Decimal | None = None,
    full_time_weekly_hours: Decimal | None = None,
    hired_on: date | None = None,
    level_started_on: date | None = None,
    seniority: SeniorityFact | None = None,
    career_months: int | None = None,
) -> tuple[MonthlyPayChain, ApprenticeshipScaling | None]:
    """Resolve the elementary pay chain for the period.

    Apprentice percentages reduce base, seniority and relevant allowances;
    other allowances stay whole. Part-time scaling then applies
    when ``weekly_hours < full_time_weekly_hours``. An ``in_service_on``
    allowance requires a known eligible hire date, a ``below_weekly_hours``
    one a stated shorter schedule. Stated earned steps
    persist (:func:`earned_seniority`); promotion under a repricing CCNL
    retains old steps until the next one (:func:`promoted_seniority`).

    Returns:
        :class:`~ccnl_engine.compensation.element.types.MonthlyPayChain` with each
        component rounded, and optional apprenticeship scaling.

    Raises:
        MissingRequiredFactError: When the date deciding a dual cohort is absent.
        InvalidInputError: When a named dual track belongs to another cohort.
    """
    at_change = months_before_change(
        ccnl.parameters.seniority_increments.cadence_change, seniority
    )
    if isinstance(contract_type, Apprentice):
        if contract_type.programme in _DUAL:
            older = [
                t
                for t in ccnl.apprenticeship
                if isinstance(t, ApprenticeshipPercentage)
                and t.programme is contract_type.programme
                and t.signed_before is not None
                and level.code in t.destination_levels
            ]
            if len(older) == 1:
                previous = older[0]
                if hired_on is None:
                    msg = "the dual apprentice cohort needs the contract start date"
                    raise MissingRequiredFactError(
                        msg,
                        feature="apprenticeship",
                        ruleset=ccnl.meta.ccnl_id,
                        remediation="State Employment.employment_period.",
                    )
                assert previous.signed_before is not None
                before = hired_on < previous.signed_before
                if contract_type.track is None and before:
                    contract_type = replace(contract_type, track=previous.name)
                elif contract_type.track is not None and (
                    (before and contract_type.track != previous.name)
                    or (not before and contract_type.track == previous.name)
                ):
                    msg = "the named apprentice track belongs to another cohort"
                    raise InvalidInputError(
                        msg,
                        field="Apprentice.track",
                        feature="apprenticeship",
                    )
        contract_type = completed_contract(ccnl, level, contract_type, as_of, hired_on)
    with rule_scope(ruleset=ccnl.meta.ccnl_id):
        require_preserved_seniority(
            ccnl,
            level,
            contract_type,
            as_of,
            level_started_on,
            hired_on,
            seniority_months,
            earned=seniority.earned if seniority else None,
        )
        chain, scaling = _contract_chain(
            ccnl,
            level,
            contract_type,
            as_of,
            seniority_months=seniority_months,
            increment_months=(
                seniority_months if increment_months is None else increment_months
            ),
            roles=roles,
            worker_category=worker_category,
            hired_on=hired_on,
            level_started_on=level_started_on,
            career_months=career_months,
            months_at_change=at_change,
        )
        level = transitioned_level(
            ccnl, level, contract_type, as_of, level_started_on, hired_on=hired_on
        )
        eligible_for_seniority = not isinstance(
            contract_type, Apprentice
        ) and not term_excluded(ccnl.parameters.seniority_increments, contract_type)
        if (
            seniority is not None
            and seniority.earned is not None
            and seniority_months is not None
            and eligible_for_seniority
        ):
            with rule_scope(feature="seniority"):
                stated = earned_seniority(
                    ccnl.parameters.seniority_increments,
                    level.code,
                    seniority.earned,
                    seniority.months,
                    seniority_months,
                    as_of,
                    worker_category=worker_category,
                    roles=roles,
                    months_at_change=at_change,
                )
            chain = replace(chain, seniority=stated)
        elif (
            seniority is not None
            and seniority.promotion is not None
            and seniority_months is not None
            and _reprices_on_promotion(ccnl, worker_category)
            and eligible_for_seniority
        ):
            with rule_scope(feature="seniority"):
                stated = promoted_seniority(
                    ccnl.parameters.seniority_increments,
                    level.code,
                    seniority.promotion,
                    seniority,
                    seniority_months,
                    as_of,
                    worker_category=worker_category,
                    roles=roles,
                    months_at_change=at_change,
                )
            chain = replace(chain, seniority=stated)
    chain = chain.for_hire_date(hired_on).for_weekly_hours(weekly_hours)
    chain = chain.for_fixed_term(isinstance(contract_type, FixedTerm))
    return _part_time(ccnl, chain, weekly_hours, full_time_weekly_hours), scaling


def _contract_chain(
    ccnl: CCNL,
    level: Level,
    contract_type: Permanent | FixedTerm | Apprentice,
    as_of: date,
    *,
    seniority_months: int | None,
    increment_months: int | None,
    roles: frozenset[str],
    worker_category: WorkerCategory | None,
    hired_on: date | None,
    level_started_on: date | None = None,
    career_months: int | None = None,
    months_at_change: int | None = None,
) -> tuple[MonthlyPayChain, ApprenticeshipScaling | None]:
    """Return the level or apprentice chain of the contract, full time.

    An apprentice hired by the day of the CCNL apprentice cohort is paid
    the increment of the cohort.

    Returns:
        The chain and the apprenticeship scaling, as :func:`_resolve_chain`.
    """
    level = transitioned_level(
        ccnl, level, contract_type, as_of, level_started_on, hired_on=hired_on
    )
    count = _seniority_count(
        ccnl, level, increment_months, worker_category, contract_type, months_at_change
    )
    scaling: ApprenticeshipScaling | None = None
    if (
        isinstance(contract_type, Apprentice)
        and contract_type.programme in _DUAL
        and not any(t.name == contract_type.track for t in ccnl.apprenticeship)
    ):
        chain = dual_chain(
            ccnl,
            level,
            contract_type,
            count,
            roles,
            as_of,
            worker_category=worker_category,
            seniority_months=seniority_months,
        )
    elif isinstance(contract_type, Apprentice):
        ccnl = _cohort_rules(ccnl, hired_on)
        chain, pct, _ = _apprentice_chain(
            ccnl,
            level,
            contract_type,
            count,
            roles,
            as_of,
            worker_category=worker_category,
            seniority_months=seniority_months,
        )
        if pct is not None:
            scaled = ccnl.parameters.seniority_increments.apprentice_pct_scaled
            scaling = ApprenticeshipScaling.of(chain, pct, seniority_scaled=scaled)
            chain = chain.scaled_for_apprenticeship(pct, seniority_scaled=scaled)
            own = apprentice_supplements(
                ccnl, chain.allowances, chain.base, chain.seniority, as_of
            )
            chain = replace(chain, allowances=own)
    else:
        permanent = contract_type if isinstance(contract_type, Permanent) else None
        chosen = permanent is not None and permanent.entry_pay
        clause = None if permanent is None else permanent.entry_pay_clause
        chain = _level_chain(
            ccnl,
            entry_level(ccnl, level, chosen, hired_on, as_of, clause),
            count,
            roles,
            as_of,
            is_apprentice=False,
            worker_category=worker_category,
            seniority_months=seniority_months,
            increment_months=increment_months,
            career_months=career_months,
            level_started_on=level_started_on,
        )
    return chain, scaling
