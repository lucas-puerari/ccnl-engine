"""Seniority cohort and promotion helpers for pay chains."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.seniority.rules import (
    _resolve_seniority_count,
    term_excluded,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.models import CCNL
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.employment.inputs import (
        Apprentice,
        FixedTerm,
        Permanent,
    )


def _seniority_count(
    ccnl: CCNL,
    level: Level,
    seniority_months: int | None,
    worker_category: WorkerCategory | None,
    contract_type: Permanent | FixedTerm | Apprentice,
    months_at_change: int | None = None,
) -> int:
    """Return the seniority increments matured by the worker.

    Returns:
        Zero when the seniority is not declared.
    """
    if seniority_months is None or term_excluded(
        ccnl.parameters.seniority_increments, contract_type
    ):
        return 0
    return _resolve_seniority_count(
        ccnl.parameters.seniority_increments,
        level.code,
        None,
        seniority_months,
        worker_category=worker_category,
        months_at_change=months_at_change,
    )


def _cohort_rules(ccnl: CCNL, hired_on: date | None) -> CCNL:
    """Return the CCNL whose apprentice increment is the one of the worker.

    Returns:
        ``ccnl`` with the cohort amount as the apprentice amount when the
        worker was hired by the cohort day; ``ccnl`` itself otherwise.
    """
    rules = ccnl.parameters.seniority_increments
    cohort = rules.apprentice_cohort
    if cohort is None or hired_on is None or hired_on > cohort.in_service_on:
        return ccnl
    kept = rules.model_copy(update={"apprentice_amount": cohort.amount})
    parameters = ccnl.parameters.model_copy(update={"seniority_increments": kept})
    return ccnl.model_copy(update={"parameters": parameters})


def _reprices_on_promotion(ccnl: CCNL, category: WorkerCategory | None) -> bool:
    """Return whether the CCNL keeps the matured increments on a promotion.

    Returns:
        ``True`` when its seniority rules reprice them only at the next
        increment or keep them at the amounts of the level of origin for
        ``category``; a CCNL without the clause reprices them at once.
    """
    rule = ccnl.parameters.seniority_increments.on_promotion
    return rule is not None and (
        rule.keeps_matured(category)
        or (
            rule.at_current_rate
            and (rule.categories is None or category in rule.categories)
        )
    )
