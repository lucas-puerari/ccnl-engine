"""Direct hand oracle for the substitute portion of the TFR."""

from decimal import Decimal
from types import SimpleNamespace

import pytest

from italian_payroll_engine.contribution.tfr.services import TfrAccrual, tfr_accrual
from italian_payroll_engine.errors import InvalidInputError
from tests.unit.italian_payroll_engine.contribution.test_services import (
    _breakdown,
    _tfr_inp,
)


def test_ern_substitute_is_a_fraction_of_net_tfr() -> None:
    """2000 / 13.5 = 148.15; 0.5% of 2000 leaves 138.15; 16 transfers."""
    inp = _tfr_inp()
    inp.pension = SimpleNamespace(
        tfr_to_fund=True, tfr_notional=False, tfr_share=Decimal(1)
    )
    inp.home_pension_tfr_amount = Decimal(16)
    accrual = tfr_accrual(inp, _breakdown(("ivs_employer", "2000")))

    assert accrual == TfrAccrual(
        quota=Decimal("148.15"),
        ivs_base=Decimal(2000),
        ivs_rate=Decimal("0.005"),
        deduction=Decimal(10),
        to_pension_fund=True,
        fund_share=Decimal(16) / Decimal("138.15"),
        treasury_fund=False,
        public=None,
    )
    assert accrual.amount == Decimal("138.15")
    assert accrual.fund_share == Decimal(16) / Decimal("138.15")
    assert accrual.fund_amount == Decimal(16)
    assert accrual.kept_amount == Decimal("122.15")


def test_zero_substitute_can_equal_the_accrual_without_dividing_by_zero() -> None:
    """A month without work can transfer zero and retain the full nominal share."""
    inp = _tfr_inp()
    inp.tfr_pay = Decimal(0)
    inp.pension = SimpleNamespace(
        tfr_to_fund=True, tfr_notional=False, tfr_share=Decimal(1)
    )
    inp.home_pension_tfr_amount = Decimal(0)

    accrual = tfr_accrual(inp, _breakdown())

    assert accrual.fund_amount == Decimal(0)
    assert accrual.paid_share == Decimal(1)


def test_substitute_cannot_exceed_net_accrual() -> None:
    """A 138.16 transfer exceeds the net 138.15 quota by one cent."""
    inp = _tfr_inp()
    inp.home_pension_tfr_amount = Decimal("138.16")
    with pytest.raises(InvalidInputError) as raised:
        tfr_accrual(inp, _breakdown(("ivs_employer", "2000")))
    assert raised.value.feature == "pension_fund_contribution"
