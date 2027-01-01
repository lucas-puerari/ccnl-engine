"""An allowance is paid every month: at least twelve payments a year."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.models import Allowance


def _allowance(months: int | None, by_role: dict[str, int]) -> Allowance:
    return Allowance(
        code="A",
        description="an allowance",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(10)
                ),
            )
        ),
        months_per_year=months,
        role_months_per_year=by_role,
    )


def test_twelve_payments_are_the_least() -> None:
    """Twelve is a month's element out of the extra months."""
    kept = _allowance(12, {"viaggiatore": 12})

    assert (kept.months_per_year, kept.role_months_per_year) == (
        12,
        {"viaggiatore": 12},
    )


@pytest.mark.parametrize(
    ("months", "by_role"),
    [(11, {}), (1, {}), (None, {"viaggiatore": 11})],
    ids=["eleven", "yearly", "role"],
)
def test_fewer_payments_are_refused(
    months: int | None, by_role: dict[str, int]
) -> None:
    """A yearly amount would be paid whole every month."""
    with pytest.raises(ValidationError, match="greater than or equal to 12"):
        _allowance(months, by_role)
