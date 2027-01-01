"""YTD accumulators and credit accounts reject impossible states."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.cash.account.models import (
    EarningsYtd,
    FringeYtd,
    TaxYtd,
)
from italian_payroll_engine.tax_credit.account.models import (
    CreditAccount,
    SommaEsenteAccount,
    TrattamentoAccount,
)

if TYPE_CHECKING:
    from collections.abc import Callable

_NEG = Decimal("-0.01")


class TestAccumulators:
    """Every running total of the tax year is non-negative, but employee INPS."""

    @pytest.mark.parametrize(
        ("build", "match"),
        [
            (lambda: EarningsYtd(gross=_NEG), r"EarningsYtd\.gross"),
            (lambda: EarningsYtd(taxable=_NEG), r"EarningsYtd\.taxable"),
            (
                lambda: EarningsYtd(inps_employee=Decimal("NaN")),
                r"EarningsYtd\.inps_employee",
            ),
            (lambda: TaxYtd(irpef=_NEG), r"TaxYtd\.irpef"),
            (lambda: TaxYtd(surtax=Decimal("NaN")), r"TaxYtd\.surtax"),
            (lambda: FringeYtd(pdr=_NEG), r"FringeYtd\.pdr"),
            (lambda: TrattamentoAccount(recognized=_NEG), r"recognized"),
            (lambda: SommaEsenteAccount(due=_NEG), r"SommaEsenteAccount\.due"),
        ],
    )
    def test_rejects_a_negative_total(
        self, build: Callable[[], object], match: str
    ) -> None:
        """A negative adjustment of one run never makes a YTD total negative."""
        with pytest.raises(ValueError, match=match):
            build()

    def test_employee_inps_may_be_given_back_beyond_the_year(self) -> None:
        """A 1% IVS conguaglio paid in the next tax year can exceed its INPS."""
        assert EarningsYtd(inps_employee=_NEG).inps_employee == _NEG

    def test_fringe_taxed_above_the_value_is_rejected(self) -> None:
        """The taxed part of the fringe benefits never exceeds their value."""
        with pytest.raises(ValueError, match="taxed"):
            FringeYtd(value=Decimal("100.00"), taxed=Decimal("200.00"))

    def test_taxable_may_exceed_gross(self) -> None:
        """A fringe benefit above the threshold is taxable without cash gross."""
        earnings = EarningsYtd(gross=Decimal(100), taxable=Decimal(400))

        assert earnings.taxable > earnings.gross


class TestCreditAccount:
    """Recognized, recovered, updated due and reason of a tax credit."""

    def test_rejects_more_recovered_than_recognized(self) -> None:
        """A credit cannot be taken back beyond what was paid."""
        with pytest.raises(ValueError, match=r"SommaEsenteAccount\.recovered"):
            SommaEsenteAccount(recognized=Decimal(10), recovered=Decimal(11))

    def test_rejects_a_reason_that_is_not_a_code(self) -> None:
        """The reason is a stable machine-readable code."""
        with pytest.raises(ValueError, match="lower snake case"):
            TrattamentoAccount(reason="Not Due")

    def test_residual_is_the_excess_over_the_updated_due(self) -> None:
        """600 paid, 100 recovered, 300 due: 200 still to recover."""
        account = SommaEsenteAccount(
            recognized=Decimal(600), recovered=Decimal(100), due=Decimal(300)
        )

        assert account.net == Decimal(500)
        assert account.residual == Decimal(200)

    def test_no_residual_before_the_due_is_known(self) -> None:
        """Without a computed entitlement nothing is known to be over-paid."""
        assert CreditAccount(recognized=Decimal(600)).residual == Decimal(0)

    def test_after_splits_paid_and_recovered(self) -> None:
        """A positive amount is paid, a negative one recovered."""
        account = TrattamentoAccount(recognized=Decimal(100))

        paid = account.after(Decimal(50), Decimal(200), "within_band")
        recovered = paid.after(Decimal(-30), None, None)

        assert paid == TrattamentoAccount(
            recognized=Decimal(150), due=Decimal(200), reason="within_band"
        )
        assert recovered == TrattamentoAccount(
            recognized=Decimal(150),
            recovered=Decimal(30),
            due=Decimal(200),
            reason="within_band",
        )

    def test_kind_names_the_recovery(self) -> None:
        """Each account names the recovery plan kind of its credit."""
        assert TrattamentoAccount.KIND == "trattamento_integrativo"
        assert SommaEsenteAccount.KIND == "somma_esente"


def test_municipal_advance_is_part_of_the_surtax_withheld() -> None:
    """The acconto withheld is a part of the surtax total, never more."""
    assert TaxYtd(surtax=Decimal(50), municipal_advance=Decimal(20))
    with pytest.raises(ValueError, match="municipal_advance"):
        TaxYtd(surtax=Decimal(10), municipal_advance=Decimal(20))


@pytest.mark.parametrize(
    ("build", "message"),
    [
        (
            lambda: TaxYtd(irpef=Decimal("-0.01")),
            "TaxYtd.irpef must be a non-negative amount; got -0.01",
        ),
        (
            lambda: FringeYtd(value=Decimal(100), taxed=Decimal("100.01")),
            "FringeYtd.taxed (100.01) must be <= FringeYtd.value (100)",
        ),
        (
            lambda: TaxYtd(surtax=Decimal(10), municipal_advance=Decimal("10.01")),
            "TaxYtd.municipal_advance (10.01) must be <= TaxYtd.surtax (10)",
        ),
    ],
)
def test_the_refusal_names_the_total(build: Callable[[], object], message: str) -> None:
    """A ``ValueError`` has no field: the message names it."""
    with pytest.raises(ValueError, match="must be") as error:
        build()

    assert str(error.value) == message


def test_a_total_at_its_bound_is_accepted() -> None:
    """All the value taxed, and all the surtax a municipal advance."""
    assert FringeYtd(value=Decimal(100), taxed=Decimal(100)).taxed == 100
    assert TaxYtd(surtax=Decimal(10), municipal_advance=Decimal(10)).surtax == 10
