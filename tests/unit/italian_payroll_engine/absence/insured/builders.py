"""Contexts for direct tests of insured event handlers."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.event.handlers import _EventHandlerCtx
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.terms.services import event_hourly_terms
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from tests.integration.italian_payroll_engine.absence.insured.test_handlers import (
    _NoAbsenceRules,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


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
