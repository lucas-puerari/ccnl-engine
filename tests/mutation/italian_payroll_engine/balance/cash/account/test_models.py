"""A refused running total of the tax year says which total is wrong."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.cash.account.models import FringeYtd, TaxYtd

if TYPE_CHECKING:
    from collections.abc import Callable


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
