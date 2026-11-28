"""Yearly fund amounts charged in equal instalments in named months.

FIA, impiegati agricoli art. 42: two equal instalments by 10 January and
30 June, so 520 a year is 260 in January and in June and nothing else.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.fund.health.models import ContractualFund


def _fia() -> ContractualFund:
    (fund,) = [
        f
        for f in load_ccnl("impiegati-tecnici-agricoli").parameters.health_funds
        if f.code == "fia_sanitario"
    ]
    return fund


def test_two_instalments_split_the_year_in_half() -> None:
    """January and June are charged, half of the year each."""
    fund = _fia()
    assert fund.yearly_parts == Decimal(2)
    assert [m for m in range(1, 13) if fund.charged_on(date(2026, m, 1))] == [1, 6]


def test_a_monthly_fund_is_charged_every_month() -> None:
    """Without months the fund is charged a twelfth every month."""
    fund = _fia().model_copy(update={"charged_in_months": frozenset()})
    assert fund.yearly_parts == Decimal(12)
    assert fund.charged_on(date(2026, 3, 1)) is None


@pytest.mark.parametrize(
    ("update", "message"),
    [
        ({"charged_in_months": frozenset({13})}, "months 1-12"),
        (
            {
                "charged_in_month": {
                    "periods": [
                        {"valid_from": "2024-01-01", "valid_until": None, "value": "1"}
                    ]
                }
            },
            "charged_in_month or",
        ),
    ],
)
def test_wrong_instalment_months_are_refused(
    update: dict[str, object], message: str
) -> None:
    """A month out of the year, or both ways of charging, is refused."""
    data = _fia().model_dump() | update
    with pytest.raises(ValueError, match=message):
        ContractualFund.model_validate(data)
