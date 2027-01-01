"""Recovery decisions for the annual ulteriore detrazione and carried plans."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.tax_credit.account.models import UlterioreDetrazioneAccount
from italian_payroll_engine.tax_credit.recovery.models import (
    InstallmentRun,
    RecoveryPlan,
)
from italian_payroll_engine.tax_credit.ulteriore_detrazione.rules import (
    UlterioreSettlement,
    settle_ulteriore,
)

_RULES = load_year_rules(2026, TaxSector.INDUSTRIA, 50)
_CAPABILITY = "ulteriore_detrazione_lavoro_recovery"
_RULE = "l207-2024-art1-c7"


def test_conguaglio_and_carried_installment_decisions() -> None:
    """L. 207/2024 art. 1 c. 7: 100 EUR excess gives ten 10 EUR payments.

    A prior 70 EUR plan posts 7 EUR on this run, leaving 63 EUR. The
    annual deduction due is 35.25 EUR, separate from the 100 EUR excess.
    """
    opened = RecoveryPlan.create("ulteriore_detrazione_lavoro", Decimal(100), 10)
    settled = settle_ulteriore(
        Decimal(250),
        Decimal(150),
        Decimal("35.25"),
        UlterioreDetrazioneAccount(recognized=Decimal(100)),
        last_slot=True,
    )
    assert settled == UlterioreSettlement(
        amount=Decimal(-100),
        due=Decimal("35.25"),
        reason="overpayment_recovery_opened",
        deferred=Decimal(90),
        plan=opened.advance(),
    )
    previous = RecoveryPlan.create("ulteriore_detrazione_lavoro", Decimal(70), 10)
    posted = previous.post(InstallmentRun())
    both = replace(settled, installment=posted, residual_before=Decimal(70))
    assert both.decisions(_RULES) == (
        CalculationDecision(
            capability=_CAPABILITY,
            status=CalculationStatus.FINAL,
            reason_code="overpayment_recovery_opened",
            rule=_RULE,
            rule_version="2026.1",
            inputs={
                "annual_due": Decimal("35.25"),
                "deferred": Decimal(90),
                "compensated": Decimal(0),
            },
            amount=Decimal(-100),
        ),
        CalculationDecision(
            capability=_CAPABILITY,
            status=CalculationStatus.FINAL,
            reason_code="installment_posted",
            rule=_RULE,
            rule_version="2026.1",
            inputs={"residual_before": Decimal(70), "deferred": Decimal(90)},
            amount=Decimal(-7),
        ),
    )


def test_recovery_decision_without_a_bundle_uses_the_tax_year() -> None:
    """L. 207/2024 art. 1 c. 7: 40 EUR not due is recovered at once in 2026."""
    settled = settle_ulteriore(
        Decimal(140),
        Decimal(100),
        Decimal(0),
        UlterioreDetrazioneAccount(recognized=Decimal(40)),
        last_slot=True,
    )
    assert settled == UlterioreSettlement(
        amount=Decimal(-40), due=Decimal(0), reason="overpayment_recovered"
    )
    assert settled.decisions(_RULES.model_copy(update={"ruleset": None})) == (
        CalculationDecision(
            capability=_CAPABILITY,
            status=CalculationStatus.FINAL,
            reason_code="overpayment_recovered",
            rule=_RULE,
            rule_version="2026",
            inputs={
                "annual_due": Decimal(0),
                "deferred": Decimal(0),
                "compensated": Decimal(0),
            },
            amount=Decimal(-40),
        ),
    )


def test_sixty_euro_at_termination_is_recovered_in_full() -> None:
    """L. 207/2024 art. 1 c. 7: exactly 60 EUR needs no later installments."""
    settled = settle_ulteriore(
        Decimal(160),
        Decimal(100),
        Decimal(0),
        UlterioreDetrazioneAccount(recognized=Decimal(60)),
        last_slot=True,
        defer=False,
    )
    assert settled == UlterioreSettlement(
        amount=Decimal(-60), due=Decimal(0), reason="overpayment_recovered"
    )
    assert settled.decisions(_RULES) == (
        CalculationDecision(
            capability=_CAPABILITY,
            status=CalculationStatus.FINAL,
            reason_code="overpayment_recovered",
            rule=_RULE,
            rule_version="2026.1",
            inputs={
                "annual_due": Decimal(0),
                "deferred": Decimal(0),
                "compensated": Decimal(0),
            },
            amount=Decimal(-60),
        ),
    )
