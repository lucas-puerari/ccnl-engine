"""Missing worker category where the CCNL sets the pay itself by category."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.entry.step.rules import category_undecided
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.context.services import RunContext

CATEGORY_FACT = "category"
PAY_CATEGORY_UNKNOWN = "pay_category_unknown"
STEP_CATEGORY_UNKNOWN = "entry_level_category_unknown"


def pay_category_issue(
    ccnl: CCNL, category: WorkerCategory | None
) -> CalculationIssue | None:
    """Return the missing-fact issue of a pay that goes by an unknown category.

    The construction CCNLs pay the operai by the hour and leave their ferie
    and gratifica natalizia to the Cassa Edile, and pay the impiegati by the
    month with thirteenth and fourteenth.  A level open to both, with no
    category stated, is priced by the month: an assumption on the whole pay,
    whatever the type of contract.

    Returns:
        An incomplete issue naming ``category`` when ``category`` is unknown
        and the CCNL pays a category by the hour or sets its number of
        monthly payments by category, else ``None``.
    """
    parameters = ccnl.parameters
    hourly = parameters.hourly_pay
    by_hour = hourly is not None and bool(hourly.categories)
    if category is not None or not (
        by_hour or parameters.additional_months_by_category
    ):
        return None
    return CalculationIssue(
        code=PAY_CATEGORY_UNKNOWN,
        capability="base_salary",
        message=(
            "the CCNL sets the pay (by the hour or by the month, and the extra "
            "months) by the category of the worker, which neither the level nor "
            "the request gives: the amounts shown are those of a worker paid by "
            "the month, and what else goes by category (INPS rate, contractual "
            "fund, sickness, notice) is assumed or left out; state "
            "Employment.category"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=CATEGORY_FACT,
    )


def step_category_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing-fact issue of a passage of level due by category.

    Metalmeccanica artigianato art. 17: from the 12th to the 24th month at
    the sixth level the pay is that of the fifth for an impiegato only.

    Returns:
        An incomplete issue naming ``category`` in the months in which the
        category decides the level paid, else ``None``.
    """
    level = ctx.contract.level
    period = ctx.request.employment_period
    started_on = ctx.request.level_started_on
    if started_on is None and period is not None:
        started_on = period.started_on
    if ctx.worker_category is not None or not category_undecided(
        level, started_on, ctx.contract.tctx.competence
    ):
        return None
    waits = ", ".join(
        f"{months} months for {category.value}"
        for category, months in sorted(level.transition_category_months.items())
    )
    return CalculationIssue(
        code=STEP_CATEGORY_UNKNOWN,
        capability="base_salary",
        message=(
            f"the pay passes from level {level.code} to level "
            f"{level.transition_to} after {waits}, and the category of the "
            "worker is unknown: the amounts shown are those of the level "
            "before; state Employment.category"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=CATEGORY_FACT,
    )


def once_per_category(
    issues: tuple[CalculationIssue, ...],
) -> tuple[CalculationIssue, ...]:
    """Return ``issues`` with the unknown category of the pay named once.

    The issue on the pay stands for the others that ask for the same fact:
    the INPS rate, the contractual fund, the notice.

    Returns:
        ``issues`` in order; without the others naming the category when the
        pay itself goes by it.
    """
    if all(issue.code != PAY_CATEGORY_UNKNOWN for issue in issues):
        return issues
    return tuple(
        issue
        for issue in issues
        if issue.code == PAY_CATEGORY_UNKNOWN or issue.fact != CATEGORY_FACT
    )
