"""Pass only the retained TFR quota to the termination settlement stage."""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import BonusEvent, TerminationTFREvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    PensionFundEnrolment,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.services import variable_events
from italian_payroll_engine.period.step.services import RunEvents, run_amounts
from italian_payroll_engine.period.step.severance.services import run_tfr_settlement
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

_CENT = Decimal("0.01")


def test_regular_run_without_advance_keeps_its_bonus_and_accrual() -> None:
    """Ordinary pay does not liquidate accrued TFR without a settlement event."""
    ctx = build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 1),
            payment_date=date(2026, 1, 27),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            employer=EmployerProfile(headcount=Headcount(50)),
            opening_state=PeriodState.zero(),
            tfr_treasury_fund=False,
            events=(BonusEvent(date(2026, 1, 12), Decimal(120)),),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    initial = RunEvents(*variable_events(ctx))
    amounts = run_amounts(ctx, initial.totals)
    final, remaining = run_tfr_settlement(ctx, initial, amounts)
    assert final == initial
    assert remaining == amounts
    assert [
        entry.amount
        for entry in final.entries
        if entry.account is AccountKind.CASH_EARNINGS
    ] == [Decimal(120)]


@pytest.mark.parametrize("fund", [False, True])
def test_termination_settles_only_the_employer_quota(*, fund: bool) -> None:
    """The first month's TFR is paid and taxed only when kept by the employer."""
    end = date(2026, 1, 31)
    employee_fund = (
        PensionFundEnrolment(
            "COMETA", Decimal("0.012"), tfr_to_fund=True, young_member=False
        )
        if fund
        else NoPensionFund()
    )
    ctx = build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 1),
            payment_date=end,
            run=PayrollRun(RunKind.TERMINATION, 1, 2026),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            employer=EmployerProfile(headcount=Headcount(50)),
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2026, 1, 1), end),
            pension_fund=employee_fund,
            tfr_treasury_fund=False,
            events=(TerminationTFREvent(end, separate_tax_rate=Decimal("0.23")),),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    initial = RunEvents(*variable_events(ctx))
    events, remaining = run_tfr_settlement(
        ctx, initial, run_amounts(ctx, initial.totals)
    )
    # Art. 2120 c.c. and L. 297/1982: C3 pay divided by 13.5, less 0.5%
    # of the contribution base (EUR 2,158 after rounding to whole euros).
    quota = (Decimal("2158.26") / Decimal("13.5")).quantize(
        _CENT, ROUND_HALF_UP
    ) - Decimal(2158) * Decimal("0.005")
    expected = [] if fund else [quota]
    assert [
        entry.amount
        for entry in events.entries
        if entry.account is AccountKind.TFR_SETTLEMENT
    ] == expected
    assert [
        entry.amount
        for entry in events.entries
        if entry.account is AccountKind.SEPARATE_TAX
    ] == [(paid * Decimal("0.23")).quantize(_CENT, ROUND_HALF_UP) for paid in expected]
    assert remaining.amounts.apart_inps == 0
    assert events.totals.tfr_advances == ()
    assert any(
        d.reason_code == ("pension_fund_tfr" if fund else "tfr_due")
        for d in events.totals.decisions
    )
    assert {
        (issue.code, issue.blocks)
        for issue in events.totals.issues
        if issue.code == "tfr_settlement_pension_fund_tfr"
    } == ({("tfr_settlement_pension_fund_tfr", True)} if fund else set())
