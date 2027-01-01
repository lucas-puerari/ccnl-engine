"""The funds posted only when the employer names them, Commercio art. 259.

The contract prints no rate of the contributo di assistenza contrattuale:
the rates below are examples an employer could state.  Level 4 hired in 2025,
1257.46 + 524.22 = 1,781.68 a month: 1.20% is 21.38, 0.10% is 1.78, 0.40% is
7.13.  The worker's share comes off the net pay after the tax: 1,525.43 with
EBT and Fondo Est alone, 1,523.65 with it.
"""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.fund.health.default.policies import (
    by_default,
    statement_notice,
)
from italian_payroll_engine.fund.health.models import ContractualFund
from italian_payroll_engine.fund.health.stated.rules import (
    with_stated_rates,
)
from italian_payroll_engine.inputs import (
    FundRate,
    FundRateBase,
)

_NATIONAL = "ascom_covelco"
_GROSS = FundRate(Decimal("0.012"), Decimal("0.001"), FundRateBase.MONTHLY_PAY)


def _fund(code: str) -> ContractualFund:
    funds = load_ccnl("commercio-confcommercio").parameters.health_funds
    return next(f for f in funds if f.code == code)


def _employer(rates: dict[str, FundRate]) -> EmployerProfile:
    return EmployerProfile(headcount=Headcount(20), fund_rates=rates)


def test_two_funds_without_a_rate_are_named() -> None:
    """One notice for all; a fund with its own amount stays."""
    fund, usual = _fund(_NATIONAL), _fund("fondo_est")
    other = fund.model_copy(update={"code": "other"})

    ready, (notice,) = with_stated_rates((fund, usual, other), _employer({}))

    assert ready == (usual,)
    assert "no rate of ascom_covelco, other, which" in notice.message


def test_a_rate_of_a_fund_with_its_amount_is_rejected() -> None:
    """The CCNL prints the quota of Fondo Est."""
    with pytest.raises(InvalidInputError) as error:
        with_stated_rates((_fund("fondo_est"),), _employer({"fondo_est": _GROSS}))
    assert "the CCNL prints the amount of fondo_est: state no rate" in str(error.value)
    assert error.value.field == "EmployerProfile.fund_rates"
    assert error.value.feature == "employer"


def test_a_fund_without_a_measure_is_named_by_the_employer() -> None:
    """Without on_statement the engine would owe an amount nobody states."""
    data = _fund(_NATIONAL).model_dump() | {"on_statement": False}
    with pytest.raises(ValidationError, match="ascom_covelco: a fund without a meas"):
        ContractualFund.model_validate(data)


def test_the_selection_of_the_funds() -> None:
    """Kept only when named; the others follow their own rule."""
    named, usual = _fund(_NATIONAL), _fund("fondo_est")
    funds = (named, usual)

    assert by_default(funds, None) == (usual,)
    assert by_default(funds, frozenset()) == (usual,)
    assert by_default(funds, frozenset({_NATIONAL})) == funds
    assert statement_notice(funds, frozenset()) == ()
    assert statement_notice((usual,), None) == ()


def test_it_has_no_alternative() -> None:
    """A fund the employer must name owes no element in its place."""
    data = _fund(_NATIONAL).model_dump() | {"group": "assistance"}
    with pytest.raises(ValidationError, match="no alternative or group"):
        ContractualFund.model_validate(data)
