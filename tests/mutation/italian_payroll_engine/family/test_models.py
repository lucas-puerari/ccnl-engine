"""The art. 12 TUIR limits of a table are ordered and its bands apart."""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.family.models import (
    IncomeIncrease,
    SpouseDeductionRules,
    SpouseIncreaseRules,
)


def _spouse(low: int, flat: int, out: int) -> SpouseDeductionRules:
    return SpouseDeductionRules(
        dependent_income_threshold=Decimal("2840.51"),
        full_amount=Decimal(800),
        low_income_reduction=Decimal(110),
        low_income_limit=Decimal(low),
        flat_amount=Decimal(690),
        flat_income_limit=Decimal(flat),
        phase_out_limit=Decimal(out),
    )


@pytest.mark.parametrize(
    "limits",
    [
        (40000, 40000, 80000),
        (15000, 80000, 80000),
        (40000, 15000, 80000),
        (15000, 80000, 40000),
    ],
)
def test_the_spouse_limits_strictly_increase(limits: tuple[int, int, int]) -> None:
    """Low below flat below phase-out."""
    with pytest.raises(ValidationError, match="low < flat < phase-out"):
        _spouse(*limits)


def test_ordered_spouse_limits_are_accepted() -> None:
    """The limits of art. 12 c. 1 lett. a."""
    rules = _spouse(15000, 40000, 80000)

    assert rules.phase_out_limit == Decimal(80000)


def _band(above: int, up_to: int) -> IncomeIncrease:
    return IncomeIncrease(
        above=Decimal(above), up_to=Decimal(up_to), amount=Decimal(10)
    )


@pytest.mark.parametrize("up_to", [29000, 28999])
def test_an_empty_increase_band_is_refused(up_to: int) -> None:
    """Above 29000 and not above 29000 holds no income."""
    with pytest.raises(ValidationError, match="is empty"):
        _band(29000, up_to)


def test_touching_bands_do_not_overlap() -> None:
    """One ends where the next one starts."""
    rules = SpouseIncreaseRules(bands=(_band(29200, 34700), _band(29000, 29200)))

    assert len(rules.bands) == 2


def test_overlapping_bands_are_refused() -> None:
    """An income would take two increases, whatever the order listed."""
    with pytest.raises(ValidationError, match="overlap at 29199"):
        SpouseIncreaseRules(bands=(_band(29199, 34700), _band(29000, 29200)))
