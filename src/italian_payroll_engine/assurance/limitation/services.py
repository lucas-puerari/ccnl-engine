"""Model limitations that concern one run.

The candidates are the engine limitations of the bundle and those the
simplification notes of the CCNL declare.  Each is matched against the
facts of the run: the CCNL, the competence date the rules were read at,
the contract type, level, category, run kind, seniority and employer
headcount of the request, the capabilities the capability report scopes as
applicable, and the engine limitations whose code path built the pay chain
or paid an event.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.assurance.limitation.notices import with_scope_notices
from italian_payroll_engine.assurance.ruleset.services import provisional_paths
from italian_payroll_engine.capability.results import CapabilityScope
from italian_payroll_engine.fund.contractual.rules import contractual_paths
from italian_payroll_engine.fund.health.yearly.rules import partial_year_paths
from italian_payroll_engine.limitation.models import HOLDING
from italian_payroll_engine.limitation.scope.models import LimitationFacts
from italian_payroll_engine.seniority.services import seniority_months_at

if TYPE_CHECKING:
    from italian_payroll_engine.capability.results import CapabilityReport
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.limitation.models import ModelLimitation
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["limitation_facts", "run_limitations"]


def limitation_facts(
    ctx: RunContext,
    report: CapabilityReport,
    traversed: frozenset[str] = frozenset(),
) -> LimitationFacts:
    """Return the facts of the run the limitation scopes are matched against.

    Returns:
        The facts of the run.
    """
    request = ctx.request
    category = ctx.worker_category
    period = request.employment_period
    return LimitationFacts(
        ccnl_id=ctx.contract.ccnl.meta.ccnl_id,
        as_of=ctx.contract.tctx.competence,
        contract_type=request.contract_type.type,
        level_code=ctx.contract.level.code,
        worker_category=None if category is None else str(category),
        run_kind=str(ctx.run_kind),
        seniority_months=seniority_months_at(
            request.seniority, ctx.contract.tctx.competence
        ),
        applicable=frozenset(
            feature
            for feature, scope in report.scope.items()
            if scope is CapabilityScope.APPLICABLE
        ),
        traversed=frozenset(ctx.chain.limitations) | traversed | contractual_paths(ctx),
        headcount=request.employer.headcount.value,
        subsector=request.employer.subsector,
        hired_on=None if period is None else period.started_on,
        legacy_pay_element=request.legacy_pay_element,
        roles=request.held_roles,
    )


def run_limitations(
    ctx: RunContext,
    report: CapabilityReport,
    events: _EventTotals,
    issues: tuple[CalculationIssue, ...],
) -> tuple[tuple[ModelLimitation, ...], tuple[CalculationIssue, ...]]:
    """Return the limitations that still hold for the run, and the noticed issues.

    Args:
        ctx: Context of the run.
        report: Capability report of the run.
        events: Totals of the events of the run: the engine limitations
            whose path they took, besides those of the pay chain.
        issues: Existing issues of the run.

    Returns:
        The applicable limitations, engine ones first, and the updated issues.
    """
    traversed = events.limitations | provisional_paths(ctx) | partial_year_paths(ctx)
    facts = limitation_facts(ctx, report, traversed)
    candidates = (*ctx.repo.load_engine_limitations(), *ctx.contract.ccnl.limitations)
    applicable = tuple(
        limitation
        for limitation in candidates
        if limitation.status in HOLDING and limitation.applies_to(facts)
    )
    return applicable, with_scope_notices(
        candidates, facts, issues, roles_stated=ctx.request.roles is not None
    )
