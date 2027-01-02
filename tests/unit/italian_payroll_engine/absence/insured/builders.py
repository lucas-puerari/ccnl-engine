"""Contexts for direct tests of insured event handlers."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.event.handlers import _EventHandlerCtx
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.terms.services import event_hourly_terms
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.event.types import WorkEvent


class _NoAbsenceRules(BundledKnowledgeRepository):
    """Use the bundled contract without a published absence quota."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Load a contract with no absence quota.

        Returns:
            The bundled contract with only its absence rule removed.
        """
        contract = super().load_ccnl(ccnl_id)
        work = present(contract.work_rules).model_copy(update={"absence_rules": None})
        return contract.model_copy(update={"work_rules": work})


def insured_request(
    month: int,
    *events: WorkEvent,
    slug: str = "metalmeccanico-federmeccanica",
    level: str = "C3",
    category: WorkerCategory | None = WorkerCategory.OPERAIO,
) -> PeriodCalculationRequest:
    """Use an employee with no seniority steps or opening accruals.

    Returns:
        A regular 2026 request for the given contract, level and month.
    """
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=month),
        payment_date=date(2026, month, 27),
        ccnl_id=slug,
        level_code=level,
        seniority=new_hire(),
        opening_state=PeriodState.zero(),
        events=events,
        category=category,
    )


def event_context(
    request: PeriodCalculationRequest, *, daily_quota: bool = True
) -> _EventHandlerCtx:
    """Build insured terms without dispatching the event under test.

    Returns:
        The event context for the first event of the request.
    """
    # Context building may value events for the contribution base of an hourly run.
    run = build_context(
        replace(request, events=()),
        bundled_repository() if daily_quota else _NoAbsenceRules(),
        bundled_policies(),
    )
    fringe = run.opening.cash.fringe
    return _EventHandlerCtx(
        evt_id="evt0",
        cp=run.cp,
        payment_date=run.contract.tctx.payment,
        resolver=run.resolver,
        context=run.policy_context,
        fringe_threshold=fringe_threshold_of(
            run.var_pay_rules.fringe_benefit, run.var_pay_rules.year, with_children=None
        ),
        cumulative_fringe=fringe.value,
        cumulative_taxed=fringe.taxed,
        insured=insured_terms(run),
        hourly=event_hourly_terms(run),
    )
