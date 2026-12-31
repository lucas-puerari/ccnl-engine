"""The issues of the seniority of a run: a fact missing, or an amount to check.

A CCNL that keeps the matured increments at the amounts of the level left
(:class:`~italian_payroll_engine.seniority.definitions.models.PromotionRepricing`)
keeps them on a move to a lower level too.  A plan that starts while the worker
does the duties of a higher level cannot tell the return to the level of the
contract, which gives the increments of that level back, from a move down for good.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.seniority.cadence.rules import months_before_change
from italian_payroll_engine.seniority.repricing.rules import promoted_seniority
from italian_payroll_engine.seniority.services import run_seniority, seniority_months_at

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["KEPT_FROM_HIGHER_LEVEL", "seniority_issues"]

#: Notice of increments kept at the amounts of a higher level the worker left.
KEPT_FROM_HIGHER_LEVEL = "seniority_kept_from_higher_level"


def seniority_issues(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Return the issues of the seniority of the run.

    Returns:
        The issue of a missing fact and the notice of the increments kept from
        a higher level, when raised.
    """
    issues = (run_seniority(ctx).issue(), _kept_from_higher_level(ctx))
    return tuple(issue for issue in issues if issue is not None)


def _kept_from_higher_level(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of increments at the amounts of a higher level left.

    Returns:
        A final notice when the CCNL keeps the amounts, no amount is stated and
        the increments kept are worth more than those of the level of the run;
        else ``None``.
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    fact, rules = request.seniority, ccnl.parameters.seniority_increments
    if fact is None or fact.promotion is None or fact.earned is not None:
        return None
    day, passage = ctx.contract.tctx.competence, fact.promotion
    months = seniority_months_at(fact, day, rules.mid_month_days)
    if (
        months is None
        or not ctx.chain.seniority
        or isinstance(request.contract_type, Apprentice)
        or rules.on_promotion is None
        or not rules.on_promotion.keeps_matured(ctx.worker_category)
    ):
        return None
    kept, own = (
        promoted_seniority(
            rules,
            ctx.contract.level.code,
            promotion,
            fact,
            months,
            day,
            worker_category=ctx.worker_category,
            roles=request.held_roles,
            months_at_change=months_before_change(rules.cadence_change, fact),
        )
        for promotion in (passage, None)
    )
    if kept <= own:
        return None
    return CalculationIssue(
        code=KEPT_FROM_HIGHER_LEVEL,
        capability="seniority",
        message=(
            f"the worker left level {passage.from_level} on "
            f"{passage.effective_on.isoformat()} and the increments keep its amounts, "
            f"{kept} a month full time and not {own}, as the CCNL does on a change "
            "of level. If it is the return to the level "
            "of the contract after duties of a higher level begun before the plan, "
            "state their first day as SeniorityFact.promotion"
        ),
        status=CalculationStatus.FINAL,
        blocks=False,
        source=None if rules.provenance is None else rules.provenance.location,
        fact="seniority",
    )
