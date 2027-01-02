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
from italian_payroll_engine.seniority.maturation.rules import (
    seniority_months_at,
    step_service_date,
)
from italian_payroll_engine.seniority.promotion.policies import restart_passage
from italian_payroll_engine.seniority.repricing.rules import promoted_seniority
from italian_payroll_engine.seniority.services import run_seniority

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
    run = run_seniority(ctx)
    issues = (
        run.issue(),
        _kept_from_higher_level(ctx),
        _earlier_nomination_notice(ctx) if run.increments else None,
    )
    return tuple(issue for issue in issues if issue is not None)


def _earlier_nomination_notice(ctx: RunContext) -> CalculationIssue | None:
    """Flag the hire clock assumed for an incomplete nomination history.

    Returns:
        A non-blocking notice when a passage between restart grades has no
        known nomination from below, otherwise None.
    """
    contract, request = ctx.contract, ctx.request
    rules = contract.ccnl.parameters.seniority_increments
    period = request.employment_period
    passage = restart_passage(
        rules,
        contract.level.code,
        request.seniority,
        getattr(period, "started_on", None),
    )
    if passage is None or passage.from_level not in rules.restart_on_promotion:
        return None
    cutoff = step_service_date(
        contract.tctx.pay,
        rules.step_start.for_category(ctx.worker_category),
        getattr(period, "ended_on", None),
    )
    if passage.effective_on > cutoff:
        return None
    return CalculationIssue(
        code="earlier_nomination_assumed_absent",
        capability="seniority",
        message=(
            f"the step clock assumes the worker was hired at {passage.from_level}; "
            "if they reached it by nomination, state the earlier nomination "
            "as SeniorityPromotion.earlier"
        ),
        status=CalculationStatus.PROVISIONAL,
        blocks=False,
        source=None if rules.provenance is None else rules.provenance.location,
        fact="seniority",
    )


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
    months = seniority_months_at(
        fact,
        day,
        rules.step_start.for_category(ctx.worker_category),
        getattr(request.employment_period, "ended_on", None),
    )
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
