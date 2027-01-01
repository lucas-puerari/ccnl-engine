"""Annual reconciliation violations retain their diagnostic values."""

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.irpef.results import TaxComputation, TaxLineItem
from italian_payroll_engine.reconciliation.ceiling.validators import (
    check_contribution_ceiling,
    check_irpef_annual_reconciliation,
    net_annual_irpef,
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


@pytest.mark.parametrize("base", [999, 1000, 1001])
def test_ivs_headroom_is_an_inclusive_ceiling_not_a_limit_on_cigs(base: int) -> None:
    """The massimale leaves 1,000 of IVS base, regardless of the uncapped CIGS base."""
    opening = PeriodState(
        accrual=EmploymentAccrualState(inps_bases=(InpsBaseYtd(2026, Decimal(121295)),))
    )
    ivs = ContributionComponent(
        "ivs_employee",
        Decimal(base),
        Decimal("0.0919"),
        (Decimal(base) * Decimal("0.0919")).quantize(Decimal("0.01")),
    )
    cigs = ContributionComponent(
        "cigs_employee", Decimal(3000), Decimal("0.003"), Decimal(9)
    )
    result = replace(
        ResultBuilder().build(),
        contribution_breakdown=ContributionBreakdown(
            ivs.amount + cigs.amount, Decimal(0), (ivs, cigs)
        ),
    )
    findings = check_contribution_ceiling(
        result, opening, RunFacts(ivs_ceiling=Decimal(122295))
    )
    if base == 1001:
        assert findings == [
            ReconciliationViolation(
                InvariantCode.CONTRIBUTION_CEILING,
                "ivs_employee base 1001 exceeds the massimale headroom 1000",
                Decimal(1000),
                Decimal(1001),
            )
        ]
    else:
        assert not findings


def test_net_annual_reconciliation_deducts_foreign_credit_once() -> None:
    """The annual gross less work deduction and foreign credit is 700-130-45."""
    computation = TaxComputation(
        Decimal(0),
        Decimal(0),
        Decimal(0),
        (
            TaxLineItem("irpef_gross", Decimal(700), "gross", "art. 11 TUIR"),
            TaxLineItem("work_deduction", Decimal(130), "deduction", "art. 13 TUIR"),
            TaxLineItem("foreign_tax_credit", Decimal(45), "credit", "art. 165 TUIR"),
        ),
    )
    assert net_annual_irpef(computation) == 700 - 130 - 45
