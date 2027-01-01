"""The period coordinator passes each stage's output to the next without payroll."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from itertools import starmap
from typing import TYPE_CHECKING
from unittest.mock import Mock, call, sentinel

import pytest

from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.capability.results import CapabilityReport
from italian_payroll_engine.contribution.results import ContributionBreakdown
from italian_payroll_engine.irpef.results import TaxComputation
from italian_payroll_engine.period import services
from italian_payroll_engine.period.input.services import period_request
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.step.services import RunEvents
from italian_payroll_engine.variable_pay.benefit.results import BenefitBreakdown
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)
from tests.unit.conftest import PayslipInUnitTestError

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def _assembled(request: PeriodCalculationRequest) -> PeriodResult:
    """Keep the assembler independent of the real payroll steps.

    Returns:
        A hand-built simulation result whose mode the coordinator must set.
    """
    zero = Decimal(0)
    return PeriodResult(
        period_id=request.period_id,
        payment_date=request.payment_date,
        run=request.run,
        period_gross=Decimal(900),
        period_net=Decimal(720),
        period_employer_cost=Decimal(1100),
        closing_state=PeriodState.zero(),
        pay_items=(),
        ledger_entries=(),
        capability_report=CapabilityReport.empty(request.period_id.year),
        contribution_breakdown=ContributionBreakdown(Decimal(80), Decimal(200), ()),
        tax_computation=TaxComputation(Decimal(100), zero, Decimal(100), ()),
        benefit_breakdown=BenefitBreakdown(zero, zero, zero, zero, zero),
        bundle_version="bundle-7",
    )


def _events(name: str, inps: int) -> RunEvents:
    """Distinguish each stage's event output from the others.

    Returns:
        A stage's distinct totals, items and ledger entries.
    """
    return RunEvents(
        Mock(
            name=f"{name} totals", inps_base=Decimal(inps), decisions=(Mock(name=name),)
        ),
        (Mock(name=f"{name} item"),),
        (Mock(name=f"{name} ledger entry"),),
    )


@pytest.mark.parametrize(
    "replaced_steps",
    [
        (),
        ("run_events", "post_run"),
        ("build_context", "post_run"),
        ("build_context", "run_events"),
    ],
)
def test_the_coordinator_fixture_refuses_any_original_payroll_step(
    period_coordinator: Callable[..., PeriodResult],
    monkeypatch: pytest.MonkeyPatch,
    replaced_steps: tuple[str, ...],
) -> None:
    """Refuse the real function until all three safety steps are stubbed."""
    for name in replaced_steps:
        monkeypatch.setattr(services, name, Mock())
    with pytest.raises(PayslipInUnitTestError) as error:
        period_coordinator(period_request(period(commercio_l4(), 1)))
    assert str(error.value).startswith("replace the period coordinator's steps first:")
    assert set(str(error.value).partition(": ")[2].split(", ")) == {
        "build_context",
        "run_events",
        "post_run",
    }.difference(replaced_steps)


@pytest.mark.parametrize("omit_commissions", [False, True])
@pytest.mark.parametrize("deduction", [None, Decimal(17)])
def test_period_routes_each_stage_to_the_next_in_order(
    period_coordinator: Callable[..., PeriodResult],
    monkeypatch: pytest.MonkeyPatch,
    *,
    omit_commissions: bool,
    deduction: Decimal | None,
) -> None:
    """Rebuild only for omitted days; post the final amounts, recoveries and entries."""
    request = replace(period_request(period(commercio_l4(), 1)), regione=None)
    domiciled = replace(request, regione="IT-88")  # Alghero is in Sardinia.
    repo, resolver = services.bundled_repository(), services.bundled_policies()
    days = (
        frozenset({date(2026, 1, 8), date(2026, 1, 9)})
        if omit_commissions
        else frozenset()
    )
    first = Mock(name="initial context", monthly_gross=Decimal(1000))
    rebuilt = Mock(name="rebuilt context", monthly_gross=Decimal(1100))
    foreign = Mock(name="reduced context", monthly_gross=Decimal(900))
    active = rebuilt if omit_commissions else first
    initial, renewal, accrued, settled, charged = starmap(
        _events,
        (
            ("variable", 37),
            ("renewal", 41),
            ("accrual", 43),
            ("TFR", 47),
            ("charges", 53),
        ),
    )
    reduced_totals = Mock(name="reduced totals", inps_base=Decimal(31))
    reduced_events = RunEvents(reduced_totals, renewal.items, renewal.entries)
    steps = Mock()
    final_amounts = Mock(
        name="settled amounts",
        amounts=Mock(ulteriore=None if deduction is None else Mock(balance=deduction)),
        tax_computation=sentinel.settled_tax,
        inps_base=steps.contribution_base,
    )
    credit_entries = (Mock(name="somma entry"),)
    carried_entries = (Mock(name="carried entry"),)
    recoveries = Mock(
        somma=Mock(entries=credit_entries), carried=Mock(entries=carried_entries)
    )
    assembled = _assembled(domiciled)
    steps.context.side_effect = [first, rebuilt]
    for name, step, value in (
        ("with_domicile_region", steps.domicile, domiciled),
        ("build_context", steps.context, None),
        ("days_without_commissions", steps.omit_days, days),
        ("run_events", steps.events, initial),
        ("check_excess_leave_within_pay", steps.check_leave, None),
        ("run_renewal", steps.renewal, renewal),
        ("reduce_foreign_salary", steps.foreign, (foreign, reduced_totals)),
        ("run_amounts", steps.amounts, sentinel.initial_amounts),
        ("run_accruals", steps.accruals, accrued),
        ("run_tfr_settlement", steps.tfr, (settled, final_amounts)),
        ("run_employer_charges", steps.charges, charged),
        ("run_decisions", steps.decisions, sentinel.decisions),
        ("run_credits", steps.credits, recoveries),
        ("owed_by_worker", steps.worker_debt, Decimal(61)),
        ("board_due", steps.board, Decimal(67)),
        ("fine_due", steps.fine, Decimal(71)),
        ("post_run", steps.post, sentinel.posted),
        ("assemble_result", steps.assemble, assembled),
    ):
        step.return_value = value
        monkeypatch.setattr(services, name, step)
    steps.contribution_base.return_value = Decimal(977)

    result = period_coordinator(
        request,
        repo=repo,
        resolver=resolver,
        bundle_version="bundle-7",
        mode=EngineMode.OPERATIONAL,
    )

    # Leave is checked on the salary before reduction plus €37 of events.
    leave_pay = Decimal(1137 if omit_commissions else 1037)
    rebuild = (
        [
            call.context(
                replace(domiciled, days_without_commissions=days), repo, resolver
            )
        ]
        if omit_commissions
        else []
    )
    assert steps.mock_calls == [
        call.domicile(request, repo),
        call.context(domiciled, repo, resolver),
        call.omit_days(first),
        *rebuild,
        call.events(active),
        call.check_leave(initial.items, leave_pay),
        call.renewal(active, initial),
        call.foreign(active, renewal.totals),
        call.amounts(foreign, reduced_totals),
        call.accruals(foreign, reduced_events, sentinel.initial_amounts),
        call.tfr(foreign, accrued, sentinel.initial_amounts),
        call.charges(foreign, settled, final_amounts),
        call.decisions(foreign, charged.totals, final_amounts),
        call.credits(foreign, sentinel.settled_tax, deduction),
        call.worker_debt(charged.totals.decisions),
        call.board(charged.totals.decisions),
        call.fine(charged.totals.decisions),
        call.contribution_base(Decimal(953)),  # €900 reduced pay + €53 final INPS base.
        call.post(
            foreign,
            final_amounts.amounts,
            (*charged.entries, *credit_entries, *carried_entries),
            Decimal(61),
            Decimal(67),
            Decimal(71),
            inps_base=Decimal(977),
        ),
        call.assemble(
            foreign,
            charged,
            final_amounts,
            recoveries,
            sentinel.posted,
            sentinel.decisions,
            "bundle-7",
        ),
    ]
    assert result == replace(assembled, mode=EngineMode.OPERATIONAL)
