"""What the results of a year say about the payments of the call.

A Commercio 4th-level impiegato hired on 1 January 2026: fourteen payments.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.assurance.models import (
    BlockerCode,
    CoverageStatus,
    EvidenceStatus,
)
from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.balance.cash.account.models import EarningsYtd, TaxYtd
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.capability.results import CapabilityReport
from italian_payroll_engine.contribution.results import ContributionBreakdown
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.irpef.results import TaxComputation
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.benefit.results import BenefitBreakdown
from italian_payroll_engine.year.competence.services import calculate_competence_year
from italian_payroll_engine.year.coverage.models import UncoveredRun
from italian_payroll_engine.year.results import (
    CompetenceYearResult,
    PaymentsResult,
    TaxYearResult,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)


def _competence(limit: int | None = None, **changes: object) -> CompetenceYearResult:
    return calculate_competence_year(
        replace(year(commercio_l4()), **changes),  # type: ignore[arg-type]
        repo=bundled_repository(),
        resolver=bundled_policies(),
        limit=limit,
    )


def test_a_year_of_no_payment_is_never_payable() -> None:
    """Nothing computed: nothing covered, no rule read."""
    nothing = _competence(limit=0)

    assurance = nothing.assurance

    assert assurance.coverage is CoverageStatus.INCOMPLETE
    assert assurance.evidence is EvidenceStatus.MISSING
    assert [b.code for b in assurance.blockers] == [BlockerCode.RULE_SOURCE_WEAK]
    assert nothing.is_payable is False
    assert nothing.rulesets == ()


def test_a_year_of_no_payment_settles_nothing() -> None:
    """No payment, no conguaglio."""
    assert _competence(limit=0).conguagli == ()


def _payment(month: int) -> PaymentId:
    return PaymentId(PayrollRun.regular(2026, month).identifier, date(2026, month, 27))


def _state(*payments: PaymentId, settled: PaymentId | None = None) -> PeriodState:
    return PeriodState(
        accrual=EmploymentAccrualState(
            competence_runs=tuple(p.run_id for p in payments)
        ),
        cash=TaxCashState(tax_year=2026, payments=payments, conguaglio=settled),
    )


def _result(
    closing: PeriodState,
    *,
    gross: Decimal,
    employee: Decimal,
    employer: Decimal,
    irpef: Decimal,
    issues: tuple[CalculationIssue, ...] = (),
    decisions: tuple[CalculationDecision, ...] = (),
) -> PeriodResult:
    payment = closing.cash.payments[-1]
    year, month = payment.run_id.year, payment.run_id.month
    cp = CompetencePeriod(year=year, month=month)
    tax = LedgerEntry(
        entry_id=f"irpef_{month}",
        competence_period=cp,
        payment_date=payment.payment_date,
        pay_item_id=f"irpef_{month}",
        pay_item_kind="irpef",
        account=AccountKind.ORDINARY_TAX,
        amount=irpef,
        remittance_code="1001",
    )
    zero = Decimal(0)
    return PeriodResult(
        period_id=PeriodId(year, month),
        payment_date=payment.payment_date,
        run=PayrollRun.of(payment.run_id),
        period_gross=gross,
        period_net=gross - employee - irpef,
        period_employer_cost=gross + employer,
        closing_state=closing,
        pay_items=(),
        ledger_entries=(tax,),
        capability_report=CapabilityReport.empty(year),
        contribution_breakdown=ContributionBreakdown(employee, employer, ()),
        tax_computation=TaxComputation(irpef, zero, irpef, ()),
        benefit_breakdown=BenefitBreakdown(zero, zero, zero, zero, zero),
        issues=issues,
        decisions=decisions,
    )


def test_year_totals_cover_only_the_two_assessed_payments() -> None:
    """The opening payment and an uncovered month are not counted in the totals."""
    jan, feb, mar, apr = (_payment(m) for m in (1, 2, 3, 4))
    opening = _state(jan)
    opening = replace(
        opening, cash=replace(opening.cash, earnings=EarningsYtd(gross=Decimal(500)))
    )
    second = _state(jan, feb)
    last = _state(jan, feb, mar)
    year_result = PaymentsResult(
        (
            _result(
                second,
                gross=Decimal(1000),
                employee=Decimal(90),
                employer=Decimal(240),
                irpef=Decimal(60),
            ),
            _result(
                last,
                gross=Decimal(1200),
                employee=Decimal(110),
                employer=Decimal(280),
                irpef=Decimal(70),
            ),
        ),
        opening,
        mode=EngineMode.OPERATIONAL,
        uncovered_runs=(
            UncoveredRun(
                apr,
                "ccnl/test",
                "base_salary",
                date(2026, 4, 30),
                None,
                "no applicable pay table",
                None,
            ),
        ),
    )
    assert year_result.annual_gross == 1000 + 1200
    assert year_result.annual_net == 1000 - 90 - 60 + 1200 - 110 - 70
    assert year_result.annual_employer_cost == 1000 + 240 + 1200 + 280
    assert year_result.coverage.assessed == (feb, mar)
    assert year_result.coverage.closed == (jan,)
    assert year_result.coverage.uncovered == (apr,)
    assert year_result.coverage.is_partial
    assert year_result.closing_state == last
    (f24,) = year_result.remittance_summary()
    assert f24.account is AccountKind.ORDINARY_TAX
    assert f24.remittance_code == "1001"
    assert f24.amount == 60 + 70
    assert (BlockerCode.RUN_NOT_COMPUTED, "2026-04-regular") in {
        (blocker.code, blocker.detail) for blocker in year_result.blockers
    }
    assert not year_result.is_payable
    assert not year_result.is_net_pay_payable
    assert not year_result.is_employer_cost_complete


def test_year_issue_deduplication_does_not_remove_distinct_amounts() -> None:
    """One missing fact is listed once; the same code with new words is not."""
    first = CalculationIssue(
        "inps_minimum_base_unknown",
        "EUR 10 unsettled",
        CalculationStatus.INCOMPLETE,
        fact="opening_state",
    )
    second = replace(first, message="EUR 20 unsettled")
    jan, feb = _payment(1), _payment(2)
    one = CalculationDecision(
        "irpef",
        CalculationStatus.FINAL,
        "requirements_met",
        "r",
        "1",
        amount=Decimal(100),
    )
    two = replace(one, amount=Decimal(120))
    zero = Decimal(0)
    year_result = PaymentsResult(
        (
            _result(
                _state(jan),
                gross=Decimal(100),
                employee=zero,
                employer=zero,
                irpef=zero,
                issues=(first,),
                decisions=(one,),
            ),
            _result(
                _state(jan, feb),
                gross=Decimal(120),
                employee=zero,
                employer=zero,
                irpef=zero,
                issues=(replace(first), second),
                decisions=(two,),
            ),
        ),
        PeriodState.zero(),
        mode=EngineMode.SIMULATION,
    )
    assert [
        (issue.code, issue.message, issue.blocks) for issue in year_result.issues
    ] == [
        ("inps_minimum_base_unknown", "EUR 10 unsettled", True),
        ("inps_minimum_base_unknown", "EUR 20 unsettled", True),
    ]
    assert tuple(decision.amount for decision in year_result.decisions) == (
        Decimal(100),
        Decimal(120),
    )


def test_both_annual_results_select_the_payment_that_settled() -> None:
    """An adjustment retains the conguaglio and year-end resets cash, not accrual."""
    dec = _payment(12)
    adj = PaymentId(PayrollRun.adjustment(2026, 12).identifier, date(2026, 12, 30))
    before = _state(dec, settled=dec)
    closing = _state(dec, adj, settled=dec)
    closing = replace(
        closing, cash=replace(closing.cash, tax=TaxYtd(irpef=Decimal(15)))
    )
    zero = Decimal(0)
    periods = tuple(
        _result(state, gross=zero, employee=zero, employer=zero, irpef=zero)
        for state in (before, closing)
    )
    tax = TaxYearResult(
        periods,
        PeriodState.zero(),
        mode=EngineMode.SIMULATION,
        tax_year=2026,
        payments=(dec, adj),
    )
    competence = CompetenceYearResult(
        periods,
        PeriodState.zero(),
        mode=EngineMode.SIMULATION,
        year=2026,
        calendar=WorkCalendar.from_additional_months(2026, 12),
    )
    assert tax.conguaglio == dec
    expected = PeriodState(accrual=closing.accrual, cash=TaxCashState(tax_year=2027))
    for result in (tax, competence):
        assert result.conguagli == (dec,)
        assert result.next_opening_state == expected


def test_unsettled_competence_result_preserves_the_unfinished_state() -> None:
    """An open cash year retains its actual payment instead of resetting it."""
    state = _state(_payment(1))
    result = CompetenceYearResult(
        (),
        state,
        mode=EngineMode.SIMULATION,
        year=2026,
        calendar=WorkCalendar.from_additional_months(2026, 12),
    )
    assert result.closing_state is state
    assert result.next_opening_state is state
