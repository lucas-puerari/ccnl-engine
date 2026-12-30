"""Neutral inputs for tests of the annual IRPEF computation."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.irpef.computation.models import (
    AnnualTaxFacts,
    TaxCreditPosition,
    WithholdingPosition,
)
from italian_payroll_engine.irpef.rules import DAYS_IN_YEAR
from italian_payroll_engine.tax_credit.recovery.models import InstallmentRun
from italian_payroll_engine.withholding.rules import NO_PAY

if TYPE_CHECKING:
    from italian_payroll_engine.withholding.rules import PayPeriod

_ZERO = Decimal(0)
ANNUAL_TAX_FACTS = AnnualTaxFacts(
    eligible_work_days=DAYS_IN_YEAR,
    fixed_term=False,
    external_income=_ZERO,
    substitute_income=_ZERO,
    family_deductions=_ZERO,
    art15=_ZERO,
    foreign_taxes=(),
)
OPENING_TAX_CREDITS = TaxCreditPosition(
    opening_tratt_ytd=_ZERO,
    recovery_plan=None,
    ulteriore_account=None,
    ulteriore_plan=None,
    somma_paid=None,
)
ORDINARY_TAX_RUN = InstallmentRun()


def tax_withholding(
    remaining_slots: int,
    *,
    period: PayPeriod = NO_PAY,
    opening_irpef_withheld: Decimal = _ZERO,
    carried_shortfall: Decimal = _ZERO,
    postponed_irpef: Decimal = _ZERO,
) -> WithholdingPosition:
    """Build the withholding position with the specified slots remaining.

    Returns:
        Withholding inputs with no pay or opening balances unless specified.
    """
    return WithholdingPosition(
        remaining_slots=remaining_slots,
        period=period,
        opening_irpef_withheld=opening_irpef_withheld,
        carried_shortfall=carried_shortfall,
        postponed_irpef=postponed_irpef,
    )
