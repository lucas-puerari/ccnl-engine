"""Boundaries and structured validation of INPS pay history inputs."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.base.inputs import (
    InpsSicknessBase,
    SpettacoloSicknessBase,
)

if TYPE_CHECKING:
    from collections.abc import Callable

_ZERO = Decimal(0)


@pytest.mark.parametrize(
    ("base", "field"),
    [
        (
            lambda: InpsSicknessBase(Decimal(-1), _ZERO),
            "InpsSicknessBase.theoretical_pay",
        ),
        (
            lambda: InpsSicknessBase(_ZERO, _ZERO, full_month_pay=Decimal(-1)),
            "InpsSicknessBase.full_month_pay",
        ),
        (
            lambda: InpsSicknessBase(_ZERO, _ZERO, paid_days=0),
            "InpsSicknessBase.paid_days",
        ),
        (lambda: SpettacoloSicknessBase(Decimal(-1), 1), "SpettacoloSicknessBase.pay"),
        (
            lambda: SpettacoloSicknessBase(_ZERO, 367),
            "SpettacoloSicknessBase.contributions",
        ),
    ],
)
def test_pay_base_rejects_bad_amounts_and_day_counts(
    base: Callable[[], InpsSicknessBase | SpettacoloSicknessBase], field: str
) -> None:
    """Negative gross, zero days and 367 contributions state invalid history."""
    with pytest.raises(InvalidInputError) as raised:
        base()
    assert (raised.value.code, raised.value.field, raised.value.feature) == (
        "invalid_input",
        field,
        "sickness",
    )


def test_a_zero_amount_and_one_paid_day_are_permitted() -> None:
    """The positive lower bound is for day counts, not for money."""
    base = InpsSicknessBase(_ZERO, _ZERO, paid_days=1, full_month_pay=_ZERO)
    assert (base.paid_days, base.full_month_pay) == (1, _ZERO)
    assert SpettacoloSicknessBase(_ZERO, 1).contributions == 1
    assert SpettacoloSicknessBase(_ZERO, 366).contributions == 366
