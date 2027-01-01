"""The TFR of a run with an occupational fund or a public regime."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from italian_payroll_engine.agreement.validity.rules import ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.contribution.occupational_fund.models import (
    OccupationalFund,
)
from italian_payroll_engine.contribution.tfr.services import TfrAccrual, tfr_accrual
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import PublicEndOfService
from italian_payroll_engine.pension_fund.models import ComplementaryPensionRules
from italian_payroll_engine.pension_fund.rules import PensionFundTerms
from tests.unit.italian_payroll_engine.contribution.test_services import (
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


def test_occupational_tfr_cannot_also_go_to_a_pension_fund() -> None:
    """The incompatible destinations are rejected with pension-fund context."""
    inp = _tfr_inp()
    inp.occupational_fund = OccupationalFund(
        pension_employer=Decimal(0),
        pension_employee=Decimal(0),
        injury_employer=Decimal(0),
        injury_employee=Decimal(0),
        tfr_employer=Decimal("0.01"),
        surcharge=Decimal(0),
        pension_until_age=65,
    )
    inp.pension = PensionFundTerms(
        fund=load_ccnl("logistica-trasporto-confetra").parameters.employer_funds[0],
        rate_period=ValidityPeriod(
            valid_from=date(2025, 1, 1), valid_until=None, value=Decimal("0.01")
        ),
        employer_rate=Decimal("0.01"),
        employee_rate=Decimal("0.01"),
        employee_min_rate=None,
        tfr_to_fund=True,
        rules=ComplementaryPensionRules(
            deduction_cap=Decimal("5164.57"), solidarity_rate=Decimal("0.10")
        ),
    )

    with pytest.raises(InvalidInputError) as exc:
        tfr_accrual(inp, _breakdown())

    assert exc.value.feature == "pension_fund"
    assert str(exc.value) == "occupational fund TFR cannot be sent to a pension fund"


def test_the_tfr_at_inps_keeps_the_regime_and_the_quota() -> None:
    """DPCM 20 dicembre 1999: 6.91% of 2,000 = 138.20, accrued by INPS."""
    inp = _tfr_inp(PublicEndOfService.TFR_INPS)
    inp.rules.tfr.public_rate = Decimal("0.0691")
    inp.rules.tfr.additional_ivs = None

    accrual = tfr_accrual(inp, _breakdown())

    assert accrual.public is PublicEndOfService.TFR_INPS
    assert accrual.quota == Decimal("138.20")
    assert accrual.notional


@pytest.mark.parametrize(
    ("public", "destination"),
    [(PublicEndOfService.TFS, "tfs"), (None, "tfr_company_account")],
)
def test_the_destination_is_the_regime_or_the_account(
    public: PublicEndOfService | None, destination: str
) -> None:
    """A worker under the TFS accrues no TFR; else the account says where."""
    accrual = TfrAccrual(quota=Decimal(100), public=public)

    expected = destination if public else accrual.account.value
    assert accrual.destination == expected


def test_the_tfr_at_inps_is_notional_there() -> None:
    """Nothing is accrued by the employer."""
    accrual = TfrAccrual(quota=Decimal(100), public=PublicEndOfService.TFR_INPS)

    assert accrual.destination == "inps_notional"
    assert accrual.amount == Decimal(0)
