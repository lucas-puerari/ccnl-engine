"""The variable elements of the days away, for the TFR base."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.variable_pay.reflection.policies import suspension_tfr

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.services import InsuredTerms


_DAY = date(2026, 3, 2)


def _terms(share: str, **piecework: str) -> InsuredTerms:
    pay = SimpleNamespace(
        tfr_share=Decimal(share),
        agreed_share=Decimal(9999),
        quota=SimpleNamespace(divisor=Decimal(26)),
        tfr_piecework={
            _DAY + timedelta(int(name[1:])): Decimal(value)
            for name, value in piecework.items()
        },
    )
    return cast("InsuredTerms", SimpleNamespace(pay=pay, absence=None))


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
    assert suspension_tfr(_terms(share), Decimal(units), ()) == Decimal(amount)


def test_the_piecework_is_that_of_the_days_away() -> None:
    """Two days of the three, 12.00 and 6.004: added before the cent, 96.15 + 18.01."""
    terms = _terms("500", d0="12", d1="6.004", d2="99")

    assert suspension_tfr(terms, Decimal(5), (_DAY, _DAY + timedelta(1))) == Decimal(
        "114.16"
    )


@pytest.mark.parametrize(
    "terms", [None, cast("InsuredTerms", SimpleNamespace(pay=None))]
)
def test_without_the_pay_of_the_month_nothing_is_added(
    terms: InsuredTerms | None,
) -> None:
    """A CCNL without a daily quota deducts no day either."""
    assert suspension_tfr(terms, Decimal(5), (_DAY,)) == 0
