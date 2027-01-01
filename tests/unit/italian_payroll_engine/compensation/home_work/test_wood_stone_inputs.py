"""Validate the public home-work premiums independently of the tariff pay."""

from __future__ import annotations

from decimal import Decimal
from typing import cast

import pytest

from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.errors import InvalidInputError

_FIELDS = ["night_hours", "holiday_hours", "night_holiday_hours"]


@pytest.mark.parametrize("field", _FIELDS)
@pytest.mark.parametrize(
    "invalid",
    ["1", None, object(), [1], 1.5, True, Decimal("NaN"), Decimal("-0.01")],
)
def test_home_work_premium_hours_reject_invalid(field: str, invalid: object) -> None:
    """An invalid premium hour must fail before calculation, not become zero."""
    with pytest.raises(InvalidInputError) as caught:
        HomeWorkFacts(Decimal(100), **cast("dict[str, Decimal]", {field: invalid}))
    assert (caught.value.field, caught.value.feature) == (
        f"HomeWorkFacts.{field}",
        "base_salary",
    )


@pytest.mark.parametrize("field", _FIELDS)
def test_home_work_premium_hours_accept_zero_and_positive(field: str) -> None:
    """Zero, an hour, and a fractional hour are each valid Decimal hours."""
    for value in (Decimal(0), Decimal("0.5"), Decimal(1)):
        facts = HomeWorkFacts(Decimal(100), **{field: value})
        assert getattr(facts, field) == value


def test_ern_may_equal_the_whole_tariff() -> None:
    """All EUR 100 may be ERN when there are no other tariff components."""
    facts = HomeWorkFacts(Decimal(100), ern_tariff_pay=Decimal(100))
    assert facts.ern_tariff_pay == facts.tariff_pay == Decimal(100)
