"""Period-first payroll calculation of one competence month, and its bundled sources.

The run is computed in four stages: the request is normalised into a
:class:`~italian_payroll_engine.period.context.services.RunContext`; the
pipeline of :mod:`~italian_payroll_engine.period.step.services` posts
(1) variable events, extra-month settlements and the renewal increment, (2)
INPS contributions, TFR accrual, IRPEF via conguaglio YTD and surtax, (3) the
Cassa Edile accruals of a run without hours worked net of their real
withholdings, the TFR settlement the engine computes and the employer charges,
(4) credits and recoveries, (5) pay items and ledger entries after the
withholding cap; the result is then assembled with its closing YTD state and
checked.

The API layer builds its defaults through these factories so that it depends
on the application layer only, never on the concrete loaders.
"""

from __future__ import annotations

from dataclasses import replace
from functools import cache
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.commission.services import (
    days_without_commissions,
)
from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.compensation.board.price.services import board_due
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.payslip.services import check_excess_leave_within_pay
from italian_payroll_engine.period.posting.services import post_run, run_credits
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.result.services import assemble_result
from italian_payroll_engine.period.step.accrual.services import run_accruals
from italian_payroll_engine.period.step.arrears.services import run_arrears
from italian_payroll_engine.period.step.employer.services import run_employer_charges
from italian_payroll_engine.period.step.renewal.services import run_renewal
from italian_payroll_engine.period.step.services import (
    run_amounts,
    run_decisions,
    run_events,
)
from italian_payroll_engine.period.step.severance.services import run_tfr_settlement
from italian_payroll_engine.personal_withholding.fine.services import fine_due
from italian_payroll_engine.personal_withholding.foreign.services import (
    reduce_foreign_salary,
)
from italian_payroll_engine.surtax.jurisdiction.services import with_domicile_region
from italian_payroll_engine.termination.notice.debt.services import owed_by_worker

if TYPE_CHECKING:
    from italian_payroll_engine.pay_item.policies import PolicyResolver
    from italian_payroll_engine.period.ports import KnowledgeRepository
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.period.results import PeriodResult


__all__ = [
    "bundled_policies",
    "bundled_repository",
]


def calculate_period(
    request: PeriodCalculationRequest,
    *,
    repo: KnowledgeRepository,
    resolver: PolicyResolver,
    bundle_version: str | None = None,
    mode: EngineMode = EngineMode.SIMULATION,
) -> PeriodResult:
    """Compute payroll for one competence period using the period-first model.

    Args:
        request: Period calculation input: CCNL, level, period, YTD state and
            optional variable events.
        repo: Knowledge repository the run reads; the facade passes its own.
        resolver: Policy resolver of the pay-item treatments.
        bundle_version: Knowledge-bundle version string to embed in the result.
            ``None`` when called outside a :class:`PayrollEngine` context.
        mode: Payability policy recorded on the result; ``operational``
            blocks every ``draft`` ruleset.

    Returns:
        A :class:`~italian_payroll_engine.period.results.PeriodResult`
        with gross, net, employer cost, closing YTD state, pay items and ledger.

    A run that cannot close next in the tax year, or whose unpaid absences
    deduct more than its pay, raises ``InvalidInputError``.  IRPEF and surtax
    are withheld up to the pay left and the rest is carried to the next runs
    of the tax year
    (:func:`~italian_payroll_engine.withholding.cap.services.cap_withholding`);
    unpaid absences that leave less pay than the other
    deductions raise ``OutOfScopeError``, as does ferie taken in excess
    withheld for more than the pay.
    A closing state or a reconciliation invariant that fails raises
    ``DataIntegrityError``: it indicates an internal consistency error.
    """
    request = with_domicile_region(request, repo)
    ctx = build_context(request, repo, resolver)
    left_out = days_without_commissions(ctx)
    if left_out:
        request = replace(request, days_without_commissions=left_out)
        ctx = build_context(request, repo, resolver)
    events = run_events(ctx)
    pay = ctx.monthly_gross + events.totals.inps_base
    check_excess_leave_within_pay(events.items, pay)
    events = run_renewal(ctx, events)
    ctx, reduced_totals = reduce_foreign_salary(ctx, events.totals)
    events = replace(events, totals=reduced_totals)
    amounts = run_amounts(ctx, events.totals)
    events, amounts = run_arrears(ctx, events, amounts)
    events = run_accruals(ctx, events, amounts)
    events = run_tfr_settlement(ctx, events, amounts)
    events = run_employer_charges(ctx, events, amounts)
    decisions = run_decisions(ctx, events.totals, amounts)
    ulteriore = amounts.amounts.ulteriore
    recoveries = run_credits(
        ctx, amounts.tax_computation, None if ulteriore is None else ulteriore.balance
    )
    posted = post_run(
        ctx,
        amounts.amounts,
        events.entries + recoveries.somma.entries + recoveries.carried.entries,
        owed_by_worker(events.totals.decisions),
        board_due(events.totals.decisions),
        fine_due(events.totals.decisions),
        inps_base=amounts.inps_base(ctx.monthly_gross + events.totals.inps_base),
    )
    result = assemble_result(
        ctx, events, amounts, recoveries, posted, decisions, bundle_version
    )
    return replace(result, mode=mode)


def bundled_repository() -> KnowledgeRepository:
    """Return the repository backed by the package-bundled JSON files.

    Returns:
        A new
        :class:`~italian_payroll_engine.period.repositories.BundledKnowledgeRepository`.
    """
    return BundledKnowledgeRepository()


@cache
def bundled_policies() -> PolicyResolver:
    """Return the pay-item policy resolver of the bundled Italian ruleset.

    Returns:
        A freshly loaded
        :class:`~italian_payroll_engine.pay_item.policies.PolicyResolver`.
    """
    return load_policy_resolver()
