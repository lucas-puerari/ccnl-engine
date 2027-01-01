"""The complete public deduction decision and withholding settlement."""

from decimal import Decimal

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.balance.obligation.models import ULTERIORE_RECOVERY
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.irpef.net.rules import NetIrpef
from italian_payroll_engine.irpef.results import TaxLineItem
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.tax_credit.account.models import CreditAccount
from italian_payroll_engine.tax_credit.recovery.models import (
    InstallmentRun,
    RecoveryPlan,
)
from italian_payroll_engine.tax_credit.rules import CreditOutcome
from italian_payroll_engine.tax_credit.ulteriore_detrazione.recovery.rules import (
    ulteriore_items,
    withhold_with_ulteriore,
)
from italian_payroll_engine.tax_credit.ulteriore_detrazione.rules import (
    UlterioreSettlement,
)
from italian_payroll_engine.withholding.rules import PeriodTax

_D = Decimal


def test_annual_deduction_records_entire_decision_and_item() -> None:
    """Art. 1 c. 6 L. 207/2024: 1,000 for 365 days at 25,000 income."""
    rules = load_year_rules(2026, TaxSector.TERZIARIO, 50)
    decision, items = ulteriore_items(
        CreditOutcome(_D(1000), "full_amount"), rules, _D(25000), 365
    )
    assert decision == CalculationDecision(
        capability=ULTERIORE_RECOVERY,
        status=CalculationStatus.FINAL,
        reason_code="full_amount",
        rule="l207-2024-art1-c6",
        rule_version=str(rules.year)
        if rules.ruleset is None
        else rules.ruleset.version,
        inputs={"taxable_income": _D(25000), "eligible_work_days": "365"},
        amount=_D(1000),
    )
    assert items == (
        TaxLineItem(
            name="ulteriore_detrazione",
            amount=_D(1000),
            rule_id="l207-2024-art1-c6",
            fonte="Art. 1 c. 6 L. 207/2024",
        ),
    )


def test_period_share_includes_carried_shortfall() -> None:
    """Art. 23 c. 2 DPR 600/1973: 50 + 7 carried = 57; without, 80 + 7 = 87.

    Art. 1 c. 6 L. 207/2024 makes the difference 30 of deduction recognized.
    """
    annual = NetIrpef(
        _D(1600), _D(1000), _D(0), CreditOutcome(_D(100), "full_amount"), _D(100)
    )
    assert withhold_with_ulteriore(
        annual,
        2,
        PeriodTax(_D(50), _D(80)),
        opening_irpef_withheld=_D(300),
        carried_shortfall=_D(7),
        ulteriore_account=CreditAccount(recognized=_D(200)),
        run=InstallmentRun(),
    ) == (_D(57), UlterioreSettlement(_D(30), _D(100), "share_recognized"))


def test_conguaglio_limits_deferred_recovery() -> None:
    """Art. 1 c. 7 L. 207/2024: recover 100 less 10 somma in ten parts.

    Only 40 of IRPEF can be deferred: 44.44 in the plan, 4.44 first,
    40.00 deferred; 600 - (300 + 200) = 100 without deduction and
    500 - 300 = 200 with it. Withhold 200 - 40 = 160.
    """
    annual = NetIrpef(
        _D(1600), _D(1000), _D(0), CreditOutcome(_D(100), "full_amount"), _D(100)
    )
    result = withhold_with_ulteriore(
        annual,
        1,
        PeriodTax(_D(50), _D(80)),
        opening_irpef_withheld=_D(300),
        carried_shortfall=_D(7),
        ulteriore_account=CreditAccount(recognized=_D(200)),
        run=InstallmentRun(),
        somma=_D(10),
        limit=_D(40),
    )
    assert result == (
        _D(160),
        UlterioreSettlement(
            _D(-100),
            _D(100),
            "overpayment_recovery_opened",
            deferred=_D(40),
            plan=RecoveryPlan(ULTERIORE_RECOVERY, _D("44.44"), _D("4.44"), 10, 1),
            compensated=_D(10),
        ),
    )


def test_termination_recovers_without_deferring() -> None:
    """AdE circ. 4/E/2025 par. 1.2: recover the 100 excess in full at cessation.

    Art. 23 c. 2 DPR 600/1973 gives 500 - 300 = 200 IRPEF to withhold.
    """
    annual = NetIrpef(
        _D(1600), _D(1000), _D(0), CreditOutcome(_D(100), "full_amount"), _D(100)
    )
    assert withhold_with_ulteriore(
        annual,
        1,
        PeriodTax(_D(50), _D(80)),
        opening_irpef_withheld=_D(300),
        carried_shortfall=_D(7),
        ulteriore_account=CreditAccount(recognized=_D(200)),
        run=InstallmentRun(final=True),
        somma=_D(10),
        limit=_D(40),
    ) == (
        _D(200),
        UlterioreSettlement(
            _D(-100),
            _D(100),
            "overpayment_recovered_at_termination",
            compensated=_D(10),
        ),
    )
