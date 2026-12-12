"""Level pay chain construction."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.agreement.validity.rules import SeriesGapError, rule_scope
from ccnl_engine.compensation.element.types import MonthlyPayChain
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.seniority.rules import (
    APPRENTICE_SENIORITY_VARIANT,
    _seniority_amount,
)
from ccnl_engine.types import present

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.models import Allowance, Level
    from ccnl_engine.employment.category.models import WorkerCategory


def _allowance_active(
    allowance: Allowance,
    roles: frozenset[str],
    seniority_months: int | None,
    as_of: date,
    career_months: int | None = None,
    level_started_on: date | None = None,
) -> bool:
    """Return whether an allowance is active for the given roles and service time.

    Returns:
        True when the allowance is in force on ``as_of`` and its role and
        service-months conditions are met.
    """
    if not allowance.monthly.applies_on(as_of):
        return False
    if not allowance.held_by(roles):
        return False
    threshold = allowance.service_months_threshold
    until = allowance.service_months_until
    if threshold is None and until is None:
        return True
    if allowance.level_service:
        if level_started_on is None:
            return False
        seniority_months = max(
            0,
            (as_of.year - level_started_on.year) * 12
            + as_of.month
            - level_started_on.month
            - (as_of.day < level_started_on.day),
        )
    elif allowance.career_service and career_months is not None:
        seniority_months = career_months
    if seniority_months is None:
        return False
    return (threshold is None or seniority_months >= threshold) and (
        until is None or seniority_months < until
    )


def allowance_in_month(
    allowance: Allowance, as_of: date, roles: frozenset[str] = frozenset()
) -> Allowance:
    """Return the allowance as it stands in the month of *as_of*.

    ``tfr_relevant_from`` dates the TFR relevance: before it the month's
    allowance is out of the TFR base (art. 2120 c. 2 c.c., Alimentari
    Federalimentare art. 73: the EDR counts from 1 March 2024).  A role of
    ``role_months_per_year`` the worker holds sets its payments a year.

    Returns:
        The allowance, a copy with the payments of the worker's role, and
        flagged ``tfr_relevant`` false before ``tfr_relevant_from``.

    Raises:
        ValueError: The allowance has a date but never counts for the TFR.
    """
    by_role = [m for r, m in allowance.role_months_per_year.items() if r in roles]
    if by_role:
        allowance = allowance.model_copy(update={"months_per_year": min(by_role)})
    start = allowance.tfr_relevant_from
    if start is None:
        return allowance
    if not allowance.tfr_relevant:
        msg = f"allowance {allowance.code}: tfr_relevant_from needs tfr_relevant true"
        raise ValueError(msg)
    if as_of >= start:
        return allowance
    return allowance.model_copy(update={"tfr_relevant": False})


def service_gated_allowances(
    level: Level, roles: frozenset[str]
) -> tuple[Allowance, ...]:
    """Return the allowances of the level gated by months of service.

    Returns:
        The allowances with a ``service_months_threshold`` or a
        ``service_months_until`` whose role, if any, the worker holds.
    """
    return tuple(
        a
        for a in level.fixed_allowances
        if (
            a.service_months_threshold is not None or a.service_months_until is not None
        )
        and a.held_by(roles)
    )


def _level_seniority(
    ccnl: CCNL,
    level: Level,
    count: int,
    as_of: date,
    worker_category: WorkerCategory | None,
    seniority_months: int | None,
    roles: frozenset[str] = frozenset(),
) -> Decimal | None:
    """Return the seniority the level pays a qualified worker, if readable.

    An apprentice with matured increments is paid the apprentice amount;
    when the CCNL declares none, the run records the CCNL limitation when
    the level pays otherwise.

    Returns:
        The level amount, ``None`` when its rule has no value at *as_of*:
        the amounts cannot be shown equal, so the simplification is kept.
    """
    try:
        return _seniority_amount(
            ccnl.parameters.seniority_increments,
            level.code,
            count,
            as_of,
            worker_category=worker_category,
            is_apprentice=False,
            seniority_months=seniority_months,
            roles=roles,
        )
    except SeriesGapError:
        return None


#: ``months_threshold`` of each extra month, as ``for_extra_month`` takes it.
_EXTRA_MONTH_THRESHOLD = {"thirteenth": 13, "fourteenth": 14}


def _percentage_supplement(
    allowance: Allowance,
    base: Decimal,
    seniority: Decimal,
    allowances: tuple[tuple[Allowance, Decimal], ...],
) -> tuple[Decimal, Decimal]:
    """Calculate a role supplement from the selected pay elements.

    Returns:
        The ordinary percentage base and its rounded role supplement.
    """
    named = allowance.percentage_base_allowances
    own_elements = base + sum(
        (
            value
            for item, value in allowances
            if item.code in named
            or (allowance.percentage_include_individual and item.individual)
        ),
        start=base * 0,
    )
    if allowance.percentage_include_seniority:
        own_elements += seniority
    # A percentage allowance always states its rate: an integrity check only.
    rate = present(allowance.percentage_rate)  # pragma: no mutate
    return own_elements, money(own_elements * rate)


def _level_chain(
    ccnl: CCNL,
    level: Level,
    count: int,
    roles: frozenset[str],
    as_of: date,
    *,
    worker_category: WorkerCategory | None = None,
    is_apprentice: bool,
    seniority_months: int | None = None,
    increment_months: int | None = None,
    career_months: int | None = None,
    level_started_on: date | None = None,
) -> MonthlyPayChain:
    with rule_scope(feature="seniority"):
        seniority = _seniority_amount(
            ccnl.parameters.seniority_increments,
            level.code,
            count,
            as_of,
            worker_category=worker_category,
            is_apprentice=is_apprentice,
            seniority_months=(
                seniority_months if increment_months is None else increment_months
            ),
            roles=roles,
        )
    unsourced = (
        is_apprentice
        and count > 0
        and ccnl.parameters.seniority_increments.apprentice_amount is None
        and seniority
        != _level_seniority(
            ccnl,
            level,
            count,
            as_of,
            worker_category,
            seniority_months if increment_months is None else increment_months,
            roles,
        )
    )
    with rule_scope(feature="base_salary"):
        allowances = tuple(
            (allowance_in_month(a, as_of, roles), a.monthly.value_at(as_of))
            for a in level.fixed_allowances
            if _allowance_active(
                a, roles, seniority_months, as_of, career_months, level_started_on
            )
        )
        base = level.base_salary.value_at(as_of)
        # Keep the ordinary-pay integration separate from contractual base pay
        # and the special supplement named in Art. 24(4) percentage bases.
        for index, (allowance, _) in enumerate(allowances):
            if allowance.percentage_rate is None:
                continue
            named = allowance.percentage_base_allowances
            own_elements, supplement = _percentage_supplement(
                allowance, base, seniority, allowances
            )
            allowances = (
                *allowances[:index],
                (allowance, supplement),
                *allowances[index + 1 :],
            )
            if allowance.floor_level is not None:
                floor = next(
                    lv for lv in ccnl.levels if lv.code == allowance.floor_level
                )
                floor_elements = floor.base_salary.value_at(as_of) + sum(
                    (
                        item.monthly.value_at(as_of)
                        for item in floor.fixed_allowances
                        if item.code in named
                    ),
                    start=base * 0,
                )
                shortfall = max(base * 0, floor_elements - own_elements)
                if shortfall:
                    integration = allowance.model_copy(
                        update={
                            "code": f"{allowance.code}_QUALIFIED_INTEGRATION",
                            "description": (
                                "Qualified-worker ordinary remuneration integration"
                            ),
                            "percentage_rate": None,
                            "percentage_base_allowances": (),
                            "floor_level": None,
                        }
                    )
                    allowances = (*allowances, (integration, shortfall))
    excluded = ccnl.parameters.seniority_increments.excluded_from_extra_months
    return MonthlyPayChain(
        base=base,
        seniority=seniority,
        allowances=allowances,
        limitations=(
            (f"{ccnl.meta.ccnl_id}/{APPRENTICE_SENIORITY_VARIANT}",)
            if unsourced
            else ()
        ),
        seniority_excluded_from=frozenset(
            _EXTRA_MONTH_THRESHOLD[kind.value] for kind in excluded
        ),
    )
