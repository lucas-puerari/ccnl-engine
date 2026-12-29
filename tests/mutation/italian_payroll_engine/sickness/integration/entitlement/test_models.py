"""From when a CCNL pays the sickness, by service and by length."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.sickness.integration.entitlement.models import (
    SicknessEntitlement,
)

_THREE = SicknessEntitlement(service_months=3)


@pytest.mark.parametrize(
    ("hired", "last_unpaid", "first_paid"),
    [
        (date(2026, 3, 1), date(2026, 5, 31), date(2026, 6, 1)),
        (date(2025, 12, 10), date(2026, 3, 9), date(2026, 3, 10)),
        # Art. 2963 c. 5 c.c.: no 31 February.
        (date(2025, 11, 30), date(2026, 2, 28), date(2026, 3, 1)),
    ],
)
def test_the_day_after_the_months(
    hired: date, last_unpaid: date, first_paid: date
) -> None:
    """The right starts on the day after the last month of service."""
    assert _THREE.before_service(last_unpaid, hired)
    assert not _THREE.before_service(first_paid, hired)


def test_nothing_to_wait_for() -> None:
    """No service asked, or a hire not stated: the day is paid."""
    day = date(2026, 3, 2)
    assert not SicknessEntitlement().before_service(day, day)
    assert not _THREE.before_service(day, None)


@pytest.mark.parametrize("field", ["service_months", "short_unpaid_days"])
def test_a_count_starts_at_one(field: str) -> None:
    """Zero is not a wait: the field is left out."""
    assert SicknessEntitlement.model_validate({field: 1}) != SicknessEntitlement()
    with pytest.raises(ValidationError, match=field):
        SicknessEntitlement.model_validate({field: 0})
