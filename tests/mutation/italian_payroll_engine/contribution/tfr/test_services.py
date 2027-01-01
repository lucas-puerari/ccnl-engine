"""The TFR of a run with an occupational fund or a public regime."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace

from italian_payroll_engine.contribution.tfr.services import tfr_accrual
from italian_payroll_engine.inputs import PublicEndOfService
from tests.mutation.italian_payroll_engine.contribution.test_services import (
    _breakdown,
    _tfr_inp,
)

_TO_FUND = SimpleNamespace(tfr_to_fund=True, tfr_notional=False, tfr_share=Decimal(1))


def test_an_occupational_fund_without_tfr_leaves_its_destination() -> None:
    """A fund that takes no TFR does not bar the pension fund or the Tesoreria."""
    inp = _tfr_inp()
    inp.occupational_fund = SimpleNamespace(tfr_employer=Decimal(0))
    inp.pension = _TO_FUND
    inp.tfr_treasury_fund = True

    accrual = tfr_accrual(inp, _breakdown())

    assert accrual.to_pension_fund
    assert accrual.treasury_fund is True


def test_the_tfr_at_inps_keeps_the_regime_and_the_quota() -> None:
    """DPCM 20 dicembre 1999: 6.91% of 2,000 = 138.20, accrued by INPS."""
    inp = _tfr_inp(PublicEndOfService.TFR_INPS)
    inp.rules.tfr.public_rate = Decimal("0.0691")
    inp.rules.tfr.additional_ivs = None

    accrual = tfr_accrual(inp, _breakdown())

    assert accrual.public is PublicEndOfService.TFR_INPS
    assert accrual.quota == Decimal("138.20")
    assert accrual.notional
