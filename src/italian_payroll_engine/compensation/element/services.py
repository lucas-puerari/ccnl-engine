"""Monthly pay chain of a run: level or apprentice chain, part-time scaling."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.apprenticeship.cohort.rules import dual_cohort
from italian_payroll_engine.apprenticeship.completion.rules import completed_contract
from italian_payroll_engine.apprenticeship.dual.rules import dual_chain
from italian_payroll_engine.apprenticeship.rules import _apprentice_chain
from italian_payroll_engine.compensation.element.rules import _level_chain
from italian_payroll_engine.compensation.element.seniority.rules import (
    _cohort_rules,
    _reprices_on_promotion,
    _seniority_count,
)
from italian_payroll_engine.compensation.element.supplement.rules import (
    apprentice_supplements,
)
from italian_payroll_engine.compensation.element.types import ApprenticeshipScaling
from italian_payroll_engine.compensation.entry.rules import entry_level
from italian_payroll_engine.compensation.entry.transition.rules import (
    require_preserved_seniority,
    transitioned_level,
)
from italian_payroll_engine.employment.apprentice.inputs import ApprenticeshipProgramme
from italian_payroll_engine.employment.inputs import Apprentice, FixedTerm, Permanent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.seniority.cadence.rules import months_before_change
from italian_payroll_engine.seniority.promotion.policies import (
    award_months,
    promotion_months,
)
from italian_payroll_engine.seniority.repricing.rules import (
    earned_seniority,
    maxed_bonus,
    promoted_seniority,
)
from italian_payroll_engine.seniority.rules import term_excluded

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.models import (
        ChainSeniority,
        ChainWorker,
    )
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.category.models import WorkerCategory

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
    worker: ChainWorker,
    service: ChainSeniority,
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
        :class:`~italian_payroll_engine.compensation.element.types.MonthlyPayChain` with
        each
        component rounded, and optional apprenticeship scaling.

    """
    seniority = service.fact
    increment_months = service.increment_months
    rules = ccnl.parameters.seniority_increments
    stated_clock = (
        service.months
        if increment_months is None
        or rules.step_start.for_category(worker.category) != "same_month"
        else increment_months
    )
    at_change = months_before_change(rules.cadence_change, seniority)
    reset = promotion_months(
        rules,
        level.code,
        seniority,
        worker.hired_on,
        as_of,
        category=worker.category,
        ended_on=worker.ended_on,
    )
    if reset is not None:
        increment_months = reset
    if isinstance(contract_type, Apprentice):
        contract_type = dual_cohort(ccnl, level, contract_type, worker.hired_on)
        contract_type = completed_contract(
            ccnl, level, contract_type, as_of, worker.hired_on
        )
    with rule_scope(ruleset=ccnl.meta.ccnl_id):
        require_preserved_seniority(
            ccnl,
            level,
            contract_type,
            as_of,
            service.level_started_on,
            worker.hired_on,
            service.months,
            earned=seniority.earned if seniority else None,
        )
        chain, scaling = _contract_chain(
            ccnl,
            level,
            contract_type,
            as_of,
            seniority_months=service.months,
            increment_months=(
                service.months if increment_months is None else increment_months
            ),
            roles=worker.roles,
            worker_category=worker.category,
            hired_on=worker.hired_on,
            level_started_on=service.level_started_on,
            career_months=service.career_months,
            months_at_change=at_change,
        )
        level = transitioned_level(
            ccnl,
            level,
            contract_type,
            as_of,
            service.level_started_on,
            hired_on=worker.hired_on,
        )
        eligible_for_seniority = not isinstance(
            contract_type, Apprentice
        ) and not term_excluded(ccnl.parameters.seniority_increments, contract_type)
        if (
            seniority is not None
            and seniority.earned is not None
            and stated_clock is not None
            and eligible_for_seniority
        ):
            then, now = award_months(
                rules,
                level.code,
                seniority,
                worker.hired_on,
                stated_clock,
                reset,
                category=worker.category,
            )
            with rule_scope(feature="seniority"):
                stated = earned_seniority(
                    rules,
                    level.code,
                    seniority.earned,
                    then,
                    now,
                    as_of,
                    worker_category=worker.category,
                    roles=worker.roles,
                    months_at_change=at_change,
                )
            chain = replace(chain, seniority=stated)
        elif (
            seniority is not None
            and seniority.promotion is not None
            and stated_clock is not None
            and _reprices_on_promotion(ccnl, worker.category)
            and eligible_for_seniority
        ):
            with rule_scope(feature="seniority"):
                stated = promoted_seniority(
                    ccnl.parameters.seniority_increments,
                    level.code,
                    seniority.promotion,
                    seniority,
                    stated_clock,
                    as_of,
                    worker_category=worker.category,
                    roles=worker.roles,
                    months_at_change=at_change,
                )
            chain = replace(chain, seniority=stated)
        if eligible_for_seniority and chain.seniority > 0:
            bonus = maxed_bonus(ccnl.parameters.seniority_increments, seniority, as_of)
            chain = replace(chain, seniority=chain.seniority + bonus)
    chain = chain.for_hire_date(worker.hired_on).for_weekly_hours(worker.weekly_hours)
    chain = chain.for_fixed_term(
        isinstance(contract_type, FixedTerm), worker.roles, worker.hired_on, as_of
    )
    chain = chain.for_apprentice(isinstance(contract_type, Apprentice))
    return _part_time(
        ccnl, chain, worker.weekly_hours, worker.full_time_weekly_hours
    ), scaling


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
            entry_level(ccnl, level, chosen, hired_on, as_of, clause, roles),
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
