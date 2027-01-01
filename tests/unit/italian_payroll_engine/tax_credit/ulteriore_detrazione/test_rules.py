"""settle_ulteriore: what one run recognizes or recovers of the ulteriore detrazione.

L. 207/2024 art. 1 c. 7: the deduction found not due at the conguaglio is
recovered in ten installments when above 60 EUR, in full otherwise.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.tax_credit.account.models import UlterioreDetrazioneAccount
from italian_payroll_engine.tax_credit.recovery.models import (
    PostedInstallment,
    RecoveryPlan,
)
from italian_payroll_engine.tax_credit.ulteriore_detrazione.rules import (
    settle_ulteriore,
)

_ZERO = Decimal(0)
_RULES = load_year_rules(2026, TaxSector.INDUSTRIA, 50)


def _account(recognized: str, recovered: str = "0") -> UlterioreDetrazioneAccount:
    return UlterioreDetrazioneAccount(
        recognized=Decimal(recognized), recovered=Decimal(recovered)
    )


class TestSettleUlteriore:
    """What one run recognizes or recovers."""

    def test_share_before_the_conguaglio(self) -> None:
        """The run recognizes what its withholding is lower by."""
        settled = settle_ulteriore(
            Decimal(100),
            Decimal("176.92"),
            Decimal(1000),
            _account("0"),
            last_slot=False,
        )
        assert settled.amount == Decimal("76.92")
        assert settled.reason == "share_recognized"
        assert settled.deferred == _ZERO

    def test_taken_back_before_the_conguaglio_is_not_deferred(self) -> None:
        """A run taking back the deduction recovers it by withholding."""
        settled = settle_ulteriore(
            Decimal(900), Decimal(100), _ZERO, _account("500"), last_slot=False
        )
        assert settled.amount == Decimal(-500)
        assert settled.reason == "recovered_by_withholding"
        assert settled.plan is None

    def test_nothing_recognized(self) -> None:
        """Without the deduction the withholding is the same."""
        settled = settle_ulteriore(
            Decimal(100), Decimal(100), _ZERO, _account("0"), last_slot=False
        )
        assert settled.reason == "not_recognized"

    def test_conguaglio_completes_the_deduction(self) -> None:
        """At the conguaglio a positive balance is recognized."""
        settled = settle_ulteriore(
            Decimal(100),
            Decimal("176.93"),
            Decimal(1000),
            _account("923.07"),
            last_slot=True,
        )
        assert settled.amount == Decimal("76.93")
        assert settled.reason == "settled_at_conguaglio"
        assert settled.decisions(_RULES) == ()

    def test_excess_up_to_sixty_is_recovered_in_full(self) -> None:
        """60 EUR found not due are withheld on the conguaglio payslip."""
        settled = settle_ulteriore(
            Decimal(160), Decimal(100), _ZERO, _account("60"), last_slot=True
        )
        assert settled.amount == Decimal(-60)
        assert settled.reason == "overpayment_recovered"
        assert settled.deferred == _ZERO
        assert settled.plan is None

    def test_excess_above_sixty_opens_ten_installments(self) -> None:
        """60.10 EUR: 6.01 on the conguaglio, nine installments deferred."""
        settled = settle_ulteriore(
            Decimal("160.10"),
            Decimal(100),
            _ZERO,
            _account("60.10"),
            last_slot=True,
        )
        assert settled.reason == "overpayment_recovery_opened"
        assert settled.deferred == Decimal("54.09")
        assert settled.plan is not None
        assert settled.plan.installments_posted == 1
        assert settled.plan.residual == Decimal("54.09")
        (decision,) = settled.decisions(_RULES)
        assert decision.capability == "ulteriore_detrazione_lavoro_recovery"
        assert decision.amount == Decimal("-60.10")
        assert decision.status == CalculationStatus.FINAL


def test_excess_is_not_deferred_without_a_later_payslip() -> None:
    """At the cessation the whole excess stays in the conguaglio IRPEF."""
    settled = settle_ulteriore(
        Decimal(500),
        Decimal(100),
        _ZERO,
        _account("400"),
        last_slot=True,
        defer=False,
    )
    assert settled.reason == "overpayment_recovered_at_termination"
    assert settled.deferred == _ZERO
    assert settled.plan is None


@pytest.mark.parametrize(
    ("somma", "limit", "deferred", "compensated"),
    [
        pytest.param("0", "1000", "360.00", "0", id="no-somma"),
        pytest.param("100", "1000", "270.00", "100", id="somma-of-100"),
        pytest.param("340", "1000", "0", "340", id="sixty-left"),
        pytest.param("500", "1000", "0", "400", id="somma-above-the-excess"),
        pytest.param("0", "90", "90.00", "0", id="tax-of-90"),
        pytest.param("0", "0", "0", "0", id="no-tax"),
    ],
)
def test_the_somma_and_the_tax_of_the_year_bound_what_is_put_off(
    somma: str, limit: str, deferred: str, compensated: str
) -> None:
    """400 not due: nine tenths of it less the somma, at most the net IRPEF."""
    settled = settle_ulteriore(
        Decimal(500),
        Decimal(100),
        _ZERO,
        _account("400"),
        last_slot=True,
        somma=Decimal(somma),
        limit=Decimal(limit),
    )
    assert settled.amount == Decimal(-400)
    assert settled.deferred == Decimal(deferred)
    assert (
        _ZERO if settled.plan is None else settled.plan.residual
    ) == settled.deferred
    (decision,) = settled.decisions(_RULES)
    assert decision.inputs["compensated"] == Decimal(compensated)
    assert decision.inputs["deferred"] == Decimal(deferred)


def test_the_balance_the_somma_esente_counts() -> None:
    """What the run gives, less what of it closes a running plan."""
    given = settle_ulteriore(
        Decimal(100), Decimal(400), Decimal(1000), _account("700"), last_slot=True
    )
    closed = PostedInstallment(_ZERO, "recovery_absorbed_by_conguaglio", None)
    plan = RecoveryPlan.create("ulteriore_detrazione_lavoro", Decimal(100), 10)
    running = PostedInstallment(Decimal(10), "installment_posted", plan)

    assert given.balance == Decimal(300)
    absorbed = replace(given, installment=closed, residual_before=Decimal(90))
    assert absorbed.balance == Decimal(210)
    assert replace(absorbed, residual_before=Decimal(450)).balance == _ZERO
    goes_on = replace(
        given, installment=running, plan=plan, residual_before=Decimal(90)
    )
    assert goes_on.balance == Decimal(300)
    undue = replace(given, amount=Decimal(-80))
    assert undue.balance == Decimal(-80)
    assert replace(
        undue, installment=closed, residual_before=Decimal(90)
    ).balance == Decimal(-80)
