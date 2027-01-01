"""Annual reconciliation violations retain their diagnostic values."""

from dataclasses import replace
from decimal import Decimal

from italian_payroll_engine.irpef.results import TaxLineItem
from italian_payroll_engine.reconciliation.ceiling.validators import (
    check_irpef_annual_reconciliation,
)
from italian_payroll_engine.reconciliation.types import (
    InvariantCode,
    ReconciliationViolation,
    RunFacts,
)
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    OPENING,
    ResultBuilder,
)


def test_withheld_mismatch_reports_due_and_withheld() -> None:
    """Gross 700 less deduction 100 is due; only 500 was withheld."""
    result = ResultBuilder(closing_irpef=Decimal(500)).build()
    cash = result.closing_state.cash
    cash = replace(cash, conguaglio=cash.payments[0])
    computation = replace(
        result.tax_computation,
        components=(
            TaxLineItem("irpef_gross", Decimal(700), "gross", "law"),
            TaxLineItem("work_deduction", Decimal(100), "deduction", "law"),
        ),
    )
    result = replace(
        result,
        closing_state=replace(result.closing_state, cash=cash),
        tax_computation=computation,
    )
    assert check_irpef_annual_reconciliation(result, OPENING, RunFacts()) == [
        ReconciliationViolation(
            InvariantCode.IRPEF_ANNUAL_RECONCILIATION,
            "IRPEF withheld YTD and shortfall differ from the net annual IRPEF",
            Decimal(600),
            Decimal(500),
        )
    ]


def test_taxable_mismatch_reports_final_and_projected() -> None:
    """Final taxable is 3000 gross less 300 INPS, not the projected 2800."""
    result = ResultBuilder(closing_irpef=Decimal(0)).build()
    cash = result.closing_state.cash
    cash = replace(
        cash,
        conguaglio=cash.payments[0],
        earnings=replace(cash.earnings, taxable=Decimal(2700)),
    )
    result = replace(result, closing_state=replace(result.closing_state, cash=cash))
    assert check_irpef_annual_reconciliation(
        result, OPENING, RunFacts(projected_taxable=Decimal(2800))
    ) == [
        ReconciliationViolation(
            InvariantCode.IRPEF_ANNUAL_RECONCILIATION,
            "IRPEF settled on a taxable income other than the final one",
            Decimal(2700),
            Decimal(2800),
        )
    ]
