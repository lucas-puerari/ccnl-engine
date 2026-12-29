"""Missing work province, or provincial table, of a CCNL with a family."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.meal.site.rules import site_meal_issue
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.territorial.element.rules import element_series, in_force

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "CALLER_STATED",
    "CAPABILITY",
    "CONDITION_UNSTATED",
    "PROVINCIAL_FACT",
    "WORK_PROVINCE_FACT",
    "caller_stated_issue",
    "condition_issue",
    "province_issues",
    "provincial_issue",
    "territorial_issue",
]

PROVINCIAL_FACT = "provincial_pay_element"
WORK_PROVINCE_FACT = "work_province"
#: Notice of the provincial elements the employer states and did not.
CALLER_STATED = "territorial_value_caller_stated"
#: Notice of the provincial elements paid in full on a condition not stated.
CONDITION_UNSTATED = "territorial_condition_unstated"
#: Capability the provincial elements are reported under.
CAPABILITY = "territorial_supplement"


def territorial_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the issue of the provincial table of the run, when one is open.

    Returns:
        An incomplete issue naming ``work_province`` when the CCNL declares
        a territorial family of ``every_province`` and the province is
        unknown, a provisional notice for one of ``listed_provinces``; an
        incomplete rule issue when no table of the family covers the province, or the
        table leaves elements of the worker unpriced; else ``None``.
    """
    contract = ctx.contract
    family = contract.ccnl.meta.territorial_family
    province = ctx.request.work_province
    if contract.territorial_gap == "work_province_unknown":
        if contract.ccnl.meta.territorial_coverage == "listed_provinces":
            return _listed_province_issue(ctx, family or "")
        return CalculationIssue(
            code="work_province_unknown",
            capability=CAPABILITY,
            message=(
                f"the CCNL pays the provincial elements of the {family} tables "
                "by the province of work, which is not stated: the amounts "
                "shown leave them out; state PeriodFacts.work_province"
            ),
            status=CalculationStatus.INCOMPLETE,
            fact=WORK_PROVINCE_FACT,
        )
    if contract.territorial_gap == "territorial_table_missing":
        return CalculationIssue(
            code="territorial_table_missing",
            capability=CAPABILITY,
            message=(
                f"the bundle holds no {family} table for {province}: the "
                "amounts shown leave out its provincial elements and funds"
            ),
            status=CalculationStatus.INCOMPLETE,
            cause=IssueCause.RULE,
        )
    if contract.territorial_unpriced:
        return CalculationIssue(
            code="territorial_value_missing",
            capability=CAPABILITY,
            message=(
                f"the {family} table of {province} has no value of "
                f"{', '.join(contract.territorial_unpriced)} for this worker "
                f"on {contract.tctx.competence} (no period in force, or the "
                "worker category is not known): the amounts shown leave them out"
            ),
            status=CalculationStatus.INCOMPLETE,
            cause=IssueCause.RULE,
        )
    return None


def _listed_province_issue(ctx: RunContext, family: str) -> CalculationIssue:
    """Return the provisional issue of a family with tables in some provinces.

    Returns:
        A provisional notice naming ``work_province`` and the provinces of
        the tables: a place of work in one of them adds their elements;
        it does not block the payment.
    """
    tables = ctx.repo.load_territorial_tables(family)
    provinces = sorted({p for table in tables for p in table.provinces})
    elements = sorted({e.code for table in tables for e in table.elements})
    return CalculationIssue(
        code="work_province_unknown",
        capability=CAPABILITY,
        message=(
            f"the CCNL pays the elements of the {family} tables "
            f"({', '.join(elements)}) to a worker whose place of work is in "
            f"{', '.join(provinces)}; the province of work is not stated, so "
            "the amounts shown leave them out and hold elsewhere: state "
            "PeriodFacts.work_province"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=WORK_PROVINCE_FACT,
        blocks=False,
    )


def caller_stated_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of the provincial elements the employer must state.

    Returns:
        A provisional, non-blocking notice naming the elements of the
        province of work no signed document gives an amount of, owed to the
        worker's category (all of them when the category is not known), that
        the run does not state; ``None`` when there is none.
    """
    family = ctx.contract.ccnl.meta.territorial_family
    province = ctx.request.work_province
    if family is None or province is None:
        return None
    category = ctx.worker_category
    stated = {e.code for e in ctx.request.employer.second_level_elements}
    missing = sorted({
        item.code
        for table in ctx.repo.load_territorial_tables(family)
        if province in table.provinces
        for item in table.caller_stated
        if item.code not in stated
        and (category is None or item.categories is None or category in item.categories)
    })
    if not missing:
        return None
    return CalculationIssue(
        code=CALLER_STATED,
        capability=CAPABILITY,
        message=(
            f"no signed document of {province} read gives the amount of "
            f"{', '.join(missing)}: the amounts shown leave them out; state "
            "them as EmployerProfile.second_level_elements of these codes if "
            "the worker is owed them"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.RULE,
        blocks=False,
    )


def condition_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of the conditioned provincial elements paid in full.

    Returns:
        A provisional, non-blocking notice naming the elements of the table
        of the province of work the run pays to the worker's category (all
        of them when the category is not known) with a value on the day,
        that the CCNL owes on a
        condition of the employer (``parameters.territorial_conditions``)
        and whose share the employer does not state, with the condition;
        ``None`` when there is none.
    """
    ccnl = ctx.contract.ccnl
    conditions = {c.code: c.condition for c in ccnl.parameters.territorial_conditions}
    family = ccnl.meta.territorial_family
    province = ctx.request.work_province
    if not conditions or family is None or province is None:
        return None
    category = ctx.worker_category
    stated = ctx.request.employer.territorial_shares
    level, day = ctx.request.level_code, ctx.contract.tctx.competence
    paid = sorted({
        element.code
        for table in ctx.repo.load_territorial_tables(family)
        if province in table.provinces
        for element in table.elements
        if element.code in conditions
        and element.code not in stated
        and element.kind != "fund_rate"
        and element.applies_to(category) is not False
        and in_force((element_series(element, level),), day)
    })
    if not paid:
        return None
    named = "; ".join(f"{code}: {conditions[code]}" for code in paid)
    return CalculationIssue(
        code=CONDITION_UNSTATED,
        capability=CAPABILITY,
        message=(
            f"the provincial elements {', '.join(paid)} of {province} are "
            f"paid in full, owed only on a condition of the employer ({named}); "
            "state EmployerProfile.territorial_shares of these codes (0 when "
            "not owed) if the condition does not hold"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.RULE,
        fact="territorial_shares",
        blocks=False,
    )


def province_issues(ctx: RunContext) -> tuple[CalculationIssue | None, ...]:
    """Return the issue of the provincial table and its non-blocking notices.

    Returns:
        :func:`territorial_issue`, :func:`caller_stated_issue`,
        :func:`condition_issue` and the issue of the days of a site meal
        allowance.
    """
    return (
        territorial_issue(ctx),
        caller_stated_issue(ctx),
        condition_issue(ctx),
        site_meal_issue(ctx),
    )


def provincial_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing-fact issue of a national element left out.

    Returns:
        An incomplete issue naming ``provincial_pay_element`` when the level
        has an element a provincial one replaces and the employer does not
        say whether one is in force, else ``None``.
    """
    unknown = ctx.contract.provincial_unknown
    if not unknown:
        return None
    return CalculationIssue(
        code="provincial_pay_element_unknown",
        capability="base_salary",
        message=(
            f"the level pays {', '.join(unknown)} only where no provincial "
            "element replaces it, and the employer does not say whether one "
            "is in force: the amounts shown leave it out; state "
            "EmployerProfile.provincial_pay_element"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=PROVINCIAL_FACT,
    )
