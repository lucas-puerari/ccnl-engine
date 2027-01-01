"""The rate an employer states for a fund the CCNL prints none of."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.fund.health.stated.inputs import FundRate, FundRateBase

_RATE = FundRate(Decimal("0.012"), Decimal("0.001"), FundRateBase.MINIMUM)


def test_the_rates_of_the_funds_are_frozen() -> None:
    """A mapping of fund codes to rates, empty when nothing is stated."""
    rates = {"ascom_covelco": _RATE}
    profile = EmployerProfile(headcount=Headcount(5), fund_rates=rates)
    rates.clear()
    assert dict(profile.fund_rates) == {"ascom_covelco": _RATE}
    assert dict(EmployerProfile(headcount=Headcount(5)).fund_rates) == {}


@pytest.mark.parametrize(
    "rates",
    [["ascom"], {" ": _RATE}, {1: _RATE}, {"ascom": Decimal("0.012")}],
    ids=["no-mapping", "blank", "no-code", "no-rate"],
)
def test_other_fund_rates_are_rejected(rates: object) -> None:
    """The message names the field and what it takes."""
    with pytest.raises(InvalidInputError) as error:
        EmployerProfile(headcount=Headcount(5), fund_rates=rates)  # type: ignore[arg-type]
    assert str(error.value).startswith(
        "EmployerProfile.fund_rates must be a mapping of fund codes to FundRate"
    )
    assert error.value.field == "EmployerProfile.fund_rates"
    assert error.value.feature == "employer"


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"employer": Decimal("-0.01")}, "FundRate.employer"),
        ({"employer": Decimal("1.2")}, "FundRate.employer"),
        ({"worker": 0.001}, "FundRate.worker"),
        ({"base": "gross"}, "FundRate.base"),
    ],
)
def test_a_rate_is_two_shares_and_a_base(
    changes: dict[str, object], field: str
) -> None:
    """Shares from 0 to 1; the base by its value or its member."""
    fields = {"employer": Decimal(1), "worker": Decimal(0), "base": "monthly_pay"}
    rate = FundRate(**fields)  # type: ignore[arg-type]
    assert rate.base is FundRateBase.MONTHLY_PAY
    with pytest.raises(InvalidInputError) as error:
        FundRate(**(fields | changes))  # type: ignore[arg-type]
    assert error.value.field == field
    assert error.value.feature == "employer"
