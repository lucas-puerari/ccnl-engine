"""The variable elements of the days away, for the TFR base."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.variable_pay.reflection.policies import suspension_tfr

if TYPE_CHECKING:
    from ccnl_engine.absence.insured.services import InsuredTerms


def _terms(share: str) -> InsuredTerms:
    pay = SimpleNamespace(
        tfr_share=Decimal(share),
        agreed_share=Decimal(9999),
        quota=SimpleNamespace(divisor=Decimal(26)),
    )
    return cast("InsuredTerms", SimpleNamespace(pay=pay))


@pytest.mark.parametrize(
    ("share", "units", "amount"),
    [
        ("500", "5", "96.15"),
        ("500", "26", "500.00"),
        ("500", "0", "0"),
        ("0", "5", "0"),
    ],
)
def test_the_days_take_their_share_of_the_month(
    share: str, units: str, amount: str
) -> None:
    """A twenty-sixth a day, to the cent."""
    assert suspension_tfr(_terms(share), Decimal(units)) == Decimal(amount)


@pytest.mark.parametrize(
    "terms", [None, cast("InsuredTerms", SimpleNamespace(pay=None))]
)
def test_without_the_pay_of_the_month_nothing_is_added(
    terms: InsuredTerms | None,
) -> None:
    """A CCNL without a daily quota deducts no day either."""
    assert suspension_tfr(terms, Decimal(5)) == 0
