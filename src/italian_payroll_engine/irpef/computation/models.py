"""Annual facts and opening positions used by the IRPEF computation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.tax_credit.account.models import CreditAccount
    from italian_payroll_engine.tax_credit.foreign.inputs import ForeignTaxPaid
    from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
    from italian_payroll_engine.withholding.rules import PayPeriod


@dataclass(frozen=True, slots=True, kw_only=True)
class AnnualTaxFacts:
    """Employment, other income and deductions used to assess annual IRPEF."""

    eligible_work_days: int
    fixed_term: bool
    external_income: Decimal
    substitute_income: Decimal
    family_deductions: Decimal
    art15: Decimal
    foreign_taxes: tuple[ForeignTaxPaid, ...]


@dataclass(frozen=True, slots=True, kw_only=True)
class WithholdingPosition:
    """Period pay and slots left to settle the opening IRPEF balances."""

    remaining_slots: int
    period: PayPeriod
    opening_irpef_withheld: Decimal
    carried_shortfall: Decimal
    postponed_irpef: Decimal


@dataclass(frozen=True, slots=True, kw_only=True)
class TaxCreditPosition:
    """Opening balances and recovery plans for the employment tax credits."""

    opening_tratt_ytd: Decimal
    recovery_plan: RecoveryPlan | None
    ulteriore_account: CreditAccount | None
    ulteriore_plan: RecoveryPlan | None
    somma_paid: Decimal | None
