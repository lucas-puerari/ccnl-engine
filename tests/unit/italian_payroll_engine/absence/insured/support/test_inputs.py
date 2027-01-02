"""The facts of a wage-support claim."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.absence.insured.support.inputs import WageSupportEvent
from italian_payroll_engine.errors import InvalidInputError


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("scheduled_hours", None),
        ("reference_monthly_pay", None),
        ("reference_hourly_pay", None),
        ("hours", None),
        ("deduction", None),
        ("scheduled_hours", Decimal(0)),
        ("reference_monthly_pay", Decimal(0)),
        ("reference_hourly_pay", Decimal(0)),
        ("hours", Decimal(0)),
    ],
)
def test_an_invalid_amount_is_refused_by_name(name: str, value: Decimal | None) -> None:
    """Required amounts must be present, and hours and reference pay positive."""
    facts: dict[str, Any] = {
        "event_date": date(2026, 3, 2),
        "hours": Decimal(8),
        "scheduled_hours": Decimal(160),
        "reference_monthly_pay": Decimal(2000),
        "reference_hourly_pay": Decimal(12),
        "deduction": Decimal(0),
        name: value,
    }
    with pytest.raises(InvalidInputError) as error:
        WageSupportEvent(**facts)
    assert (error.value.field, error.value.feature) == (
        f"WageSupportEvent.{name}",
        "wage_support",
    )
