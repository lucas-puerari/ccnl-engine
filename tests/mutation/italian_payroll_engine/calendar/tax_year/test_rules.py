"""The rule that attributes a run to its tax year, TUIR art. 51 c. 1."""

from __future__ import annotations

import pytest

from italian_payroll_engine.calendar.tax_year.rules import (
    monthly_payment_date,
)
from italian_payroll_engine.errors import InvalidInputError


@pytest.mark.parametrize("day", [0, 29])
def test_a_day_not_every_month_has_is_refused_as_a_payment_date(day: int) -> None:
    """Only 1 to 28 are days of every month."""
    with pytest.raises(InvalidInputError) as raised:
        monthly_payment_date(2026, 2, day)

    assert raised.value.feature == "payment_date"
