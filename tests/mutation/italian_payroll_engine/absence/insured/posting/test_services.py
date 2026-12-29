"""What a line of an insured leave takes off the TFR base beside its amount."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace

import pytest

from italian_payroll_engine.absence.insured.posting.services import _never_in_tfr


@pytest.mark.parametrize(
    ("amount", "part"),
    [("-100.00", "-2.00"), ("0.01", "0"), ("100.00", "0")],
)
def test_only_a_deduction_holds_what_the_tfr_never_had(amount: str, part: str) -> None:
    """2% of the pay is out of the TFR base: a line that pays leaves it there."""
    ctx = SimpleNamespace(
        insured=SimpleNamespace(pay=SimpleNamespace(outside_tfr=Decimal("0.02")))
    )
    found = _never_in_tfr(Decimal(amount), ctx)  # type: ignore[arg-type]
    assert found == Decimal(part)


@pytest.mark.parametrize("insured", [None, SimpleNamespace(pay=None)])
def test_without_the_pay_of_the_month_nothing_is_known(insured: object) -> None:
    """No terms, or terms without the pay chain: nothing beside the amount."""
    ctx = SimpleNamespace(insured=insured)
    assert _never_in_tfr(Decimal(-100), ctx) == 0  # type: ignore[arg-type]
