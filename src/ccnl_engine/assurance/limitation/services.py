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

from calendar import monthrange
from datetime import date, timedelta
from typing import TYPE_CHECKING

from ccnl_engine.assurance.ruleset.services import provisional_paths
from ccnl_engine.capability.results import CapabilityScope
from ccnl_engine.fund.contractual.rules import contractual_paths
from ccnl_engine.fund.health.yearly.rules import partial_year_paths
from ccnl_engine.limitation.scope.models import LimitationFacts
from ccnl_engine.seniority.services import seniority_months_at

if TYPE_CHECKING:
    from ccnl_engine.capability.results import CapabilityReport
    from ccnl_engine.event.total.handlers import _EventTotals
    from ccnl_engine.limitation.models import ModelLimitation
    from ccnl_engine.period.context.services import RunContext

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
) -> tuple[ModelLimitation, ...]:
    """Return the limitations that concern the run, engine ones first.

    Args:
        ctx: Context of the run.
        report: Capability report of the run.
        events: Totals of the events of the run: the engine limitations
            whose path they took, besides those of the pay chain.

    Returns:
        The applicable limitations, each once.
    """
    traversed = (
        events.limitations
        | provisional_paths(ctx)
        | partial_year_paths(ctx)
        | _studi_sickness_paths(ctx, events)
    )
    facts = limitation_facts(ctx, report, traversed)
    candidates = (*ctx.repo.load_engine_limitations(), *ctx.contract.ccnl.limitations)
    return tuple(
        limitation for limitation in candidates if limitation.applies_to(facts)
    )


def _studi_sickness_paths(ctx: RunContext, events: _EventTotals) -> frozenset[str]:
    """Block only runs touching the unresolved sickness bands of Studi.

    Returns:
        The paths reached by a qualifying episode, otherwise an empty set.
    """
    ccnl_id = ctx.contract.ccnl.meta.ccnl_id
    if ccnl_id != "studi-professionali-confprofessioni":
        return frozenset()
    episodes = events.sickness_episodes or ()
    month = ctx.contract.tctx.competence
    first = date(month.year, month.month, 1)
    last = date(month.year, month.month, monthrange(month.year, month.month)[1])
    paths: set[str] = set()
    active = [e for e in episodes if e.started_on <= last and e.ended_on >= first]
    counted = sum(
        (min(e.ended_on, last) - e.started_on).days + 1
        for e in episodes
        if e.started_on <= last
    )
    if active and (
        counted > 270 or any(e.started_on <= last - timedelta(days=270) for e in active)
    ):
        paths.add(f"{ccnl_id}/studi_disability_comporto_360")
    pre_signing = date(2026, 12, 3)
    old_count = sum(
        (min(e.ended_on, pre_signing) - e.started_on).days + 1
        for e in episodes
        if e.started_on <= pre_signing
    )
    if (
        first == date(2026, 12, 1)
        and old_count >= 241
        and any(
            (e.serious_illness or e.serious_illness_kind is not None)
            and e.started_on <= pre_signing
            and e.ended_on >= first
            for e in episodes
        )
    ):
        paths.add(f"{ccnl_id}/studi_sickness_december_boundary")
    return frozenset(paths)
