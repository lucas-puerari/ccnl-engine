"""Regression tests for substitute tax regime eligibility and credit recovery bugs.

Each test asserts the normatively correct behaviour of a bug that has been
fixed; "Previously" describes what the engine did before the fix.

Bugs covered:

1. Substitute tax applied unconditionally regardless of prior-year income.
   Source: L. 199/2025 art. 1 co. 9 — productivity bonus tassazione sostitutiva
   1% up to 5,000 EUR applies only to workers with reddito da lavoro dipendente
   e assimilati of the previous year within the income ceiling (80,000 EUR).
   Previously: no eligibility check; 1% is applied to every BonusEvent of kind
   "productivity_bonus", including workers above the ceiling.

2. Trattamento integrativo recovery does not use eight equal installments.
   Source: D.L. 3/2020, art. 1 comma 3 — if the amount to recover exceeds 60 EUR
   the recovery must occur in eight equal installments ("otto rate di pari
   ammontare") starting from the reconciliation payslip.
   Previously: resolve_trattamento divides the recovery by remaining periods,
   producing a rate proportional to calendar position rather than a fixed
   eight-installment plan.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.balance.cash.account.models import EarningsYtd, TaxYtd
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import BonusEvent
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.tax_credit.account.models import TrattamentoAccount
from tests.integration.italian_payroll_engine.withholding.builders import (
    identified,
    paid_before,
)

_CCNL = "metalmeccanico-federmeccanica"
_LEVEL = "C3"
_YEAR = 2026
_ZERO = Decimal(0)


def _sum_account(result: object, account: AccountKind) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account == account),  # type: ignore[attr-defined]
        _ZERO,
    )


# ---------------------------------------------------------------------------
# Bug 1 — substitute tax applied regardless of prior-year income ceiling
# ---------------------------------------------------------------------------


def test_productivity_bonus_ineligible_above_income_ceiling() -> None:
    """Productivity bonus above the income ceiling must be taxed at ordinary rates.

    Source: L. 199/2025 art. 1 co. 9 — tassazione sostitutiva 1% applies only
    for workers with prior-year reddito <= income_ceiling (variable-pay-rules-2026.json
    income_ceiling=80000).  A worker with prior-year income 90000 must have
    SUBSTITUTE_TAX = 0.00 and the bonus taxed at ordinary IRPEF rates.
    """
    bonus = BonusEvent(
        event_date=date(_YEAR, 1, 15),
        amount=Decimal("5000.00"),
        kind="productivity_bonus",
    )
    req = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        prior_year=PriorYearTaxFacts(employment_income=Decimal("90000.00")),
        period_id=PeriodId(year=_YEAR, month=1),
        payment_date=date(_YEAR, 1, 28),
        ccnl_id=_CCNL,
        level_code=_LEVEL,
        opening_state=PeriodState.zero(),
        events=(bonus,),
    )
    result = calculate_period(
        req, repo=bundled_repository(), resolver=bundled_policies()
    )

    sub_tax = _sum_account(result, AccountKind.SUBSTITUTE_TAX)
    assert sub_tax == _ZERO, (
        f"A productivity_bonus for an ineligible worker must produce "
        f"SUBSTITUTE_TAX = 0.00; got {sub_tax}."
    )


# ---------------------------------------------------------------------------
# Bug 2 — trattamento integrativo recovery not in eight equal installments
# ---------------------------------------------------------------------------


def test_trattamento_integrativo_recovery_uses_eight_installments() -> None:
    """Recovery of trattamento integrativo > 60 EUR must use eight equal installments.

    Source: D.L. 3/2020, art. 1 comma 3.

    Scenario: nine months of credit recognized at ~100/month = 900 EUR total.
    In October a large bonus (20,000 EUR) pushes annual taxable above the 28,000
    threshold, so the annual entitlement drops to 0 and the full 900 EUR must be
    recovered in 8 equal installments of 112.50 EUR.
    """
    opening = identified(
        PeriodState(
            cash=TaxCashState(
                trattamento=TrattamentoAccount(recognized=Decimal("900.00")),
                earnings=EarningsYtd(
                    gross=Decimal("20000.00"),
                    taxable=Decimal("18000.00"),
                ),
                tax=TaxYtd(irpef=Decimal("2000.00")),
            )
        ),
        paid_before(PayrollRun.regular(_YEAR, 10), day=28),
    )
    bonus = BonusEvent(
        event_date=date(_YEAR, 10, 15),
        amount=Decimal("20000.00"),
        kind="bonus",
    )
    req = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=_YEAR, month=10),
        payment_date=date(_YEAR, 10, 28),
        ccnl_id=_CCNL,
        level_code=_LEVEL,
        opening_state=opening,
        events=(bonus,),
    )
    result = calculate_period(
        req, repo=bundled_repository(), resolver=bundled_policies()
    )

    recovery = _sum_account(result, AccountKind.CREDIT_RECOVERIES)
    installment = Decimal("900.00") / 8
    assert recovery == installment, (
        f"First recovery installment must be 900/8 = {installment}; got {recovery}."
    )
    assert _sum_account(result, AccountKind.CREDITS) == Decimal(0)


def test_trattamento_integrativo_small_recovery_taken_in_one_period() -> None:
    """Recovery of trattamento integrativo <= 60 EUR must be taken in a single period.

    Source: D.L. 3/2020, art. 1 comma 3 — only amounts > 60 EUR trigger the
    eight-installment plan; smaller amounts must be recovered in one shot.

    Scenario: 50 EUR of credit recognized across 9 months, income rises above
    threshold in October.  Recovery = 50 EUR (<= 60): deducted fully in month 10.
    """
    opening = identified(
        PeriodState(
            cash=TaxCashState(
                trattamento=TrattamentoAccount(recognized=Decimal("50.00")),
                earnings=EarningsYtd(
                    gross=Decimal("20000.00"),
                    taxable=Decimal("18000.00"),
                ),
                tax=TaxYtd(irpef=Decimal("2000.00")),
            )
        ),
        paid_before(PayrollRun.regular(_YEAR, 10), day=28),
    )
    bonus = BonusEvent(
        event_date=date(_YEAR, 10, 15),
        amount=Decimal("20000.00"),
        kind="bonus",
    )
    req = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=_YEAR, month=10),
        payment_date=date(_YEAR, 10, 28),
        ccnl_id=_CCNL,
        level_code=_LEVEL,
        opening_state=opening,
        events=(bonus,),
    )
    result = calculate_period(
        req, repo=bundled_repository(), resolver=bundled_policies()
    )

    recovery = _sum_account(result, AccountKind.CREDIT_RECOVERIES)
    assert recovery == Decimal("50.00"), (
        f"Recovery ≤ 60 EUR must be fully deducted in one period; got {recovery}."
    )
