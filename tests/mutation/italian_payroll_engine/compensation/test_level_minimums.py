"""The minimum of a level does not fall, save on the day it is reparametrised."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.models import Level

_CHANGE = date(2026, 7, 1)


def _level(before: int, after: int, reparametrised_on: date | None = None) -> Level:
    periods = (
        ValidityPeriod(
            valid_from=date(2026, 1, 1), valid_until=_CHANGE, value=Decimal(before)
        ),
        ValidityPeriod(valid_from=_CHANGE, valid_until=None, value=Decimal(after)),
    )
    return Level(
        code="A",
        order=1,
        description="a level",
        base_salary=TimeSeries(periods=periods),
        reparametrised_on=reparametrised_on,
    )


@pytest.mark.parametrize("after", [1000, 1001])
def test_a_minimum_that_holds_or_rises_is_accepted(after: int) -> None:
    """Non-decreasing, so an equal minimum is fine."""
    level = _level(1000, after)

    assert level.base_salary.value_at(_CHANGE) == Decimal(after)


def test_a_minimum_that_falls_is_refused() -> None:
    """A table cannot take pay away."""
    with pytest.raises(ValidationError, match="non-decreasing"):
        _level(1000, 999)


def test_a_reparametrised_level_falls_on_that_day_only() -> None:
    """The difference stays with the worker as assegno ad personam."""
    assert _level(1000, 999, _CHANGE).base_salary.value_at(_CHANGE) == Decimal(999)
    with pytest.raises(ValidationError, match="non-decreasing"):
        _level(1000, 999, date(2026, 8, 1))
