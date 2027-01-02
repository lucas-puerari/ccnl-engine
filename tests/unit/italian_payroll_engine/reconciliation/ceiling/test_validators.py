"""Annual reconciliation violations retain their diagnostic values."""

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import Literal

import pytest

from italian_payroll_engine.balance.cash.account.models import WithholdingShortfall
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import (
    TRATTAMENTO_RECOVERY,
    ULTERIORE_RECOVERY,
    EmploymentObligations,
    RecoveryObligation,
)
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
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from italian_payroll_engine.withholding.deferral.inputs import DeferredShortfall
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    OPENING,
    YEAR,
    ResultBuilder,
)


@pytest.mark.parametrize(
    ("withheld", "within_tolerance"),
    [
        pytest.param("500", False, id="underwithheld"),
        pytest.param("599.99", True, id="one-cent-under"),
        pytest.param("600.02", False, id="two-cents-over"),
    ],
)
def test_withheld_mismatch_reports_due_and_withheld(
    withheld: str, within_tolerance: bool
) -> None:
    """Gross 700 less deduction 100 is due, with one cent of tolerance."""
    result = ResultBuilder(closing_irpef=Decimal(withheld)).build()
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
    findings = check_irpef_annual_reconciliation(result, OPENING, RunFacts())
    if within_tolerance:
        assert not findings
    else:
        assert findings == [
            ReconciliationViolation(
                InvariantCode.IRPEF_ANNUAL_RECONCILIATION,
                "IRPEF withheld YTD and shortfall differ from the net annual IRPEF",
                Decimal(600),
                Decimal(withheld),
            )
        ]


@pytest.mark.parametrize(
    ("projected", "within_tolerance"),
    [
        pytest.param("2800", False, id="overprojected"),
        pytest.param("2700.02", True, id="two-cents-over"),
        pytest.param("2699.97", False, id="three-cents-under"),
    ],
)
def test_taxable_mismatch_reports_final_and_projected(
    projected: str, within_tolerance: bool
) -> None:
    """Final taxable is 3000 gross less 300 INPS; allow two cents of rounding."""
    result = ResultBuilder(closing_irpef=Decimal(0)).build()
    cash = result.closing_state.cash
    cash = replace(
        cash,
        conguaglio=cash.payments[0],
        earnings=replace(cash.earnings, taxable=Decimal(2700)),
    )
    result = replace(result, closing_state=replace(result.closing_state, cash=cash))
    findings = check_irpef_annual_reconciliation(
        result, OPENING, RunFacts(projected_taxable=Decimal(projected))
    )
    if within_tolerance:
        assert not findings
    else:
        assert findings == [
            ReconciliationViolation(
                InvariantCode.IRPEF_ANNUAL_RECONCILIATION,
                "IRPEF settled on a taxable income other than the final one",
                Decimal(2700),
                Decimal(projected),
            )
        ]


@pytest.mark.parametrize(
    ("deferral_source", "withheld", "shortfall", "postponed"),
    [
        pytest.param(None, 480, 30, 0, id="shortfall-carried"),
        pytest.param("closing", 480, 0, 30, id="shortfall-deferred"),
        pytest.param("opening", 570, 0, 30, id="deferral-dropped-at-termination"),
    ],
)
def test_annual_reconciliation_counts_irpef_not_yet_withheld(
    deferral_source: Literal["opening", "closing"] | None,
    withheld: int,
    shortfall: int,
    postponed: int,
) -> None:
    """Add current-year unpaid IRPEF and only the ulteriore recovery residual."""
    result = ResultBuilder(closing_irpef=Decimal(withheld)).build()
    cash = result.closing_state.cash
    deferrals = (
        (
            DeferredShortfall(
                YEAR, date(YEAR, 1, 25), date(YEAR, 1, 1), Decimal(postponed)
            ),
        )
        if deferral_source is not None
        else ()
    )
    opening = replace(
        OPENING,
        cash=replace(
            OPENING.cash,
            tax_year=YEAR,
            obligations=EmploymentObligations(
                deferred_shortfall=deferrals if deferral_source == "opening" else ()
            ),
        ),
    )
    recoveries: tuple[RecoveryObligation, ...] = ()
    if deferral_source != "opening":
        # Termination leaves no open recovery plans.
        ulteriore_plan = RecoveryPlan(
            ULTERIORE_RECOVERY, Decimal(100), Decimal(10), 10, 1
        )
        other_plan = RecoveryPlan.create(TRATTAMENTO_RECOVERY, Decimal(80), 8)
        recoveries = (
            RecoveryObligation(YEAR - 1, ulteriore_plan),
            RecoveryObligation(YEAR, other_plan),
            RecoveryObligation(YEAR, ulteriore_plan),
        )
    cash = replace(
        cash,
        conguaglio=cash.payments[0],
        shortfall=WithholdingShortfall(irpef=Decimal(shortfall)),
        obligations=EmploymentObligations(
            recoveries=recoveries,
            deferred_shortfall=deferrals if deferral_source == "closing" else (),
        ),
    )
    # 480 withheld + (100 - 10) of ulteriore recovery + 30 unpaid = 600.
    # At termination: 570 withheld + 30 of dropped deferral = 600.
    annual_due = Decimal(600)
    result = replace(
        result,
        closing_state=replace(result.closing_state, cash=cash),
        tax_computation=replace(
            result.tax_computation,
            components=(TaxLineItem("irpef_gross", annual_due, "gross", "law"),),
        ),
    )
    assert not check_irpef_annual_reconciliation(result, opening, RunFacts())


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

    with_family_deduction = replace(
        computation,
        components=(
            *computation.components,
            TaxLineItem("family_deductions", Decimal(60), "family", "art. 12 TUIR"),
        ),
    )
    assert net_annual_irpef(with_family_deduction) == 700 - 130 - 60 - 45


def test_net_annual_reconciliation_ignores_a_component_that_is_not_irpef() -> None:
    """A substitute tax of 80 changes neither the gross nor the deductions."""
    computation = TaxComputation(
        Decimal(0),
        Decimal(0),
        Decimal(0),
        (
            TaxLineItem("irpef_gross", Decimal(700), "gross", "art. 11 TUIR"),
            TaxLineItem("substitute_tax", Decimal(80), "substitute", "art. 1"),
            TaxLineItem("work_deduction", Decimal(130), "deduction", "art. 13 TUIR"),
        ),
    )

    assert net_annual_irpef(computation) == Decimal(570)
