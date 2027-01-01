"""A period of a series ends after it starts and holds a value or a gap."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    ValidityPeriod,
)

_START = date(2026, 1, 1)


def _refusal(
    until: date | None, value: Decimal | None, gap: SalaryGapKind | None
) -> str:
    with pytest.raises(ValidationError) as caught:
        ValidityPeriod(valid_from=_START, valid_until=until, value=value, gap_kind=gap)
    (error,) = caught.value.errors()
    assert error["type"] == "value_error"
    return error["msg"]


@pytest.mark.parametrize("until", [_START, date(2025, 12, 31)])
def test_a_period_ends_after_it_starts(until: date) -> None:
    """The end is excluded, so a period ending on its first day holds none."""
    assert "strictly after" in _refusal(until, Decimal(1), None)


def test_a_period_of_one_day_holds() -> None:
    """The day after the start is the first valid end."""
    period = ValidityPeriod(
        valid_from=_START, valid_until=date(2026, 1, 2), value=Decimal(1)
    )

    assert period.value == Decimal(1)


@pytest.mark.parametrize(
    ("value", "gap"),
    [(None, None), (Decimal(1), next(iter(SalaryGapKind)))],
)
def test_a_period_holds_a_value_or_a_gap_and_not_both(
    value: Decimal | None, gap: SalaryGapKind | None
) -> None:
    """Neither says nothing, both contradict each other."""
    assert "exactly one of" in _refusal(None, value, gap)
