"""Missing attendance-day facts for contractual daily earnings."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.presence.models import DailyPresenceAllowance
from italian_payroll_engine.compensation.presence.rules import rates_of
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _matches(rule: DailyPresenceAllowance, kind: str) -> bool:
    """Select duty-only or ordinary presence allowances for a fact kind.

    Returns:
        Whether this allowance needs the corresponding day fact.
    """
    if kind == "duty":
        return rule.duty_floor is not None
    return rule.duty_floor is None and rule.day_kind == kind


def presence_issues(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Report missing day counts only for selected, active daily allowances.

    Unknown worker roles are reported separately before assuming which
    role-gated rules apply. Extra-month runs do not pay these daily rates.

    Returns:
        Missing-fact issues for relevant and unknown day counts.
    """
    request = ctx.request
    if ctx.payment.run_id.kind != "regular" or request.roles is None:
        return ()
    active = tuple(
        rule
        for rule in rates_of(ctx.contract.ccnl.parameters, request.employment_period)
        if rule.applies(request.roles)
        and rule.rate.applies_on(ctx.contract.tctx.competence)
        and (
            rule.eligible_levels is None
            or ctx.contract.level.code in rule.eligible_levels
        )
    )
    missing = (
        ("presence_days", "work") if request.presence_days is None else None,
        ("cash_duty_days", "duty") if request.cash_duty_days is None else None,
        (
            ("allowance_eligible_days", "eligible")
            if request.allowance_eligible_days is None
            else None
        ),
        (
            ("site_presence_days", "site")
            if request.site_presence_days is None
            else None
        ),
    )
    regular = tuple(
        CalculationIssue(
            code=f"{name}_unknown",
            capability="base_salary",
            message=(
                f"daily presence allowances "
                f"({', '.join(r.code for r in active if _matches(r, kind))}) "
                f"need the number of qualifying {kind} days in the month; "
                f"state PeriodFacts.{name} (zero if none)"
            ),
            status=CalculationStatus.INCOMPLETE,
            fact=name,
        )
        for item in missing
        if item is not None
        for name, kind in (item,)
        if any(_matches(r, kind) for r in active)
    )
    declared = request.qualifying_presence_days or {}
    unknown = [
        r.code for r in active if _matches(r, "declared") and r.code not in declared
    ]
    if not unknown:
        return regular
    return (
        *regular,
        CalculationIssue(
            code="qualifying_presence_days_unknown",
            capability="base_salary",
            message=(
                f"Daily presence allowances ({', '.join(unknown)}) need days by code "
                "in PeriodFacts.qualifying_presence_days; state zero for none"
            ),
            status=CalculationStatus.INCOMPLETE,
            fact="qualifying_presence_days",
        ),
    )
