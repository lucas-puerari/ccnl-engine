"""Electronic contractual meal vouchers on verified eligible days."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.decision.rules import _ccnl_rule
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.types import RunKind
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.inputs import WelfareEvent

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def meal_benefit(ctx: RunContext) -> tuple[WelfareEvent, ...]:
    """Value the caller's eligible days using the contract's dated daily rate.

    The caller verifies electronic delivery, canteen availability, lunch
    break or split shift, and excludes sick leave, injury, holiday, permits,
    rest, absence, maternity and disciplinary suspension. The electronic
    vouchers must satisfy the applicable tax exemption limit; paper vouchers
    are outside this input. A day count is not inferred from hours.
    Only regular and termination runs may carry eligible days.

    Returns:
        A non-remunerative benefit event, or no event when none is due.

    Raises:
        InvalidInputError: If positive days are declared for an ineligible
            employer, an extra-month run or a contract without a daily rate.
    """
    days = ctx.request.meal_benefit_days
    if not days:
        return ()
    if _below_threshold(ctx):
        minimum = ctx.contract.ccnl.parameters.meal_benefit_min_headcount
        msg = f"meal benefit requires an employer with at least {minimum} employees"
        raise InvalidInputError(msg, feature="meal_benefit")
    run = ctx.request.run
    if run is not None and run.run_kind not in {RunKind.REGULAR, RunKind.TERMINATION}:
        msg = "meal benefit days belong to a regular or termination run"
        raise InvalidInputError(msg, feature="meal_benefit")
    series = ctx.contract.ccnl.parameters.meal_benefit_daily
    competence = ctx.contract.tctx.competence
    rate = None if series is None else series.value_at(competence)
    if rate is None:
        msg = "no contractual daily meal benefit rate for this period"
        raise InvalidInputError(msg, feature="meal_benefit")
    span = ctx.request.employment_period
    if span is not None:
        employed = span.span_in_month(competence.year, competence.month)
        if employed is None or days > (employed[1] - employed[0]).days + 1:
            msg = "meal_benefit_days exceeds employed days in the competence month"
            raise InvalidInputError(msg, feature="meal_benefit")
    return (WelfareEvent(date(competence.year, competence.month, 1), rate * days),)


def _below_threshold(ctx: RunContext) -> bool:
    """Whether the employer is below the CCNL's minimum headcount, if any.

    Returns:
        True when ``meal_benefit_min_headcount`` is set and not reached.
    """
    minimum = ctx.contract.ccnl.parameters.meal_benefit_min_headcount
    return minimum is not None and ctx.request.employer.headcount.value < minimum


def meal_benefit_issue(ctx: RunContext) -> CalculationIssue | None:
    """Report an unknown eligible day count only when the daily benefit can apply.

    Returns:
        An incomplete missing-fact issue for an eligible run, or ``None``.
    """
    request = ctx.request
    competence = ctx.contract.tctx.competence
    series = ctx.contract.ccnl.parameters.meal_benefit_daily
    if (
        request.meal_benefit_days is not None
        or _below_threshold(ctx)
        or (
            request.run is not None
            and request.run.run_kind not in {RunKind.REGULAR, RunKind.TERMINATION}
        )
        or series is None
    ):
        return None
    if series.period_at(competence) is None:
        return None
    return CalculationIssue(
        code="meal_benefit_days_unknown",
        capability="welfare",
        message=(
            "eligible meal benefit days are unknown; state meal_benefit_days, "
            "including zero when none are due"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="meal_benefit_days",
    )


def meal_benefit_decisions(ctx: RunContext) -> tuple[CalculationDecision, ...]:
    """Trace the contract rate and verified day count of a meal posting.

    Returns:
        One contract-derived welfare decision for a posted meal benefit.
    """
    benefits = meal_benefit(ctx)
    if not benefits:
        return ()
    competence = ctx.contract.tctx.competence
    series = present(ctx.contract.ccnl.parameters.meal_benefit_daily)
    period = present(series.period_at(competence))
    rule, version = _ccnl_rule(ctx.contract.ccnl, competence.year)
    return (
        CalculationDecision(
            capability="welfare",
            status=CalculationStatus.FINAL,
            reason_code="contractual_meal_benefit",
            rule=f"{rule}:parameters.meal_benefit_daily",
            rule_version=version,
            source=present(period.provenance).location,
            inputs={
                "eligible_days": str(ctx.request.meal_benefit_days),
                "daily_rate": str(period.value),
            },
            amount=benefits[0].amount,
        ),
    )
