"""The facts of a wage-support claim."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.absence.insured.support.inputs import WageSupportEvent
from italian_payroll_engine.errors import InvalidInputError


@pytest.mark.parametrize(
    "name",
    [
        "scheduled_hours",
        "reference_monthly_pay",
        "reference_hourly_pay",
        "hours",
        "deduction",
    ],
)
def test_a_missing_amount_is_refused_by_name(name: str) -> None:
    """The error names the field and the feature of the wage support."""
    facts: dict[str, Any] = {
        "event_date": date(2026, 3, 2),
        "hours": Decimal(8),
        "scheduled_hours": Decimal(160),
        "reference_monthly_pay": Decimal(2000),
        "reference_hourly_pay": Decimal(12),
        "deduction": Decimal(0),
        name: None,
    }
    with pytest.raises(InvalidInputError) as error:
        WageSupportEvent(**facts)
    assert (error.value.field, error.value.feature) == (
        f"WageSupportEvent.{name}",
        "wage_support",
    )
