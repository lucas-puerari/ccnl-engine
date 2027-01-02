"""The monthly payments the year calendar of a worker is built from.

The calendar of a competence year lists the extra-month runs of the CCNL
as it applies to the worker: its sub-sector (Chimica, Lubrificanti e GPL:
a June quattordicesima) and the category of the worker (Edilizia PMI
Confapi ANIEM: 12 months for the operai, 14 for the impiegati), with the
precedence of the period.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.accrual_rule.rules import (
    with_fixed_term_accrual,
)
from italian_payroll_engine.compensation.category_months.rules import (
    subsector_months,
    with_category_months,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.context.request.material.services import (
    employer_with_level_material,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.employment.inputs import Employment
    from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan

__all__ = ["year_ccnl"]

_FEATURE = "tax_year"


def year_ccnl(ccnl: CCNL, plan: CompetenceYearPlan) -> CCNL:
    """Return ``ccnl`` with the monthly payments of the plan's sub-sector and worker.

    Returns:
        ``ccnl`` with the ``additional_months`` of the sub-sector, then of
        the worker's category, as :func:`_category_months` resolves it
        (a change between categories paid differently raises there), and
        the ratei of a fixed term by the clause the CCNL has for it.
    """
    ccnl = with_fixed_term_accrual(ccnl, plan.employment.contract_type)
    employer, _ = employer_with_level_material(
        plan.employer, plan.employment.level_code, ccnl
    )
    own = subsector_months(ccnl, employer.subsector, employer.headcount.value)
    return _category_months(own, plan)


def _category(ccnl: CCNL, employment: Employment) -> WorkerCategory | None:
    """Return the category of ``employment``: stated, else fixed by its level.

    Returns:
        The category, ``None`` when neither states one or no level matches.
    """
    if employment.category is not None:
        return employment.category
    level = next((lv for lv in ccnl.levels if lv.code == employment.level_code), None)
    return None if level is None else level.category


def _category_months(ccnl: CCNL, plan: CompetenceYearPlan) -> CCNL:
    """Return ``ccnl`` with the monthly payments of the worker's category.

    The calendar of the year is built from them, with the precedence of the
    period (stated category, else the level's), so an operaio of a CCNL
    that pays its operai 12 months has no extra-month run.

    Returns:
        ``ccnl`` with the ``additional_months`` of the worker's category.

    Raises:
        InvalidInputError: When the employment changes, during the year,
            between categories paid a different number of months: one
            calendar cannot price both.
    """
    employment = plan.employment
    categories = [_category(ccnl, employment)]
    for change in plan.employment_changes:
        employment = change.applied_to(employment)
        categories.append(_category(ccnl, employment))
    priced = [with_category_months(ccnl, category) for category in categories]
    months = {c.parameters.additional_months.model_dump_json() for c in priced}
    if len(months) > 1:
        msg = (
            f"{ccnl.meta.ccnl_id}: the employment changes during {plan.year} "
            "between categories paid a different number of months "
            f"({', '.join(str(c) for c in dict.fromkeys(categories))}): "
            "one year calendar cannot price both"
        )
        raise InvalidInputError(msg, feature=_FEATURE)
    return priced[0]
