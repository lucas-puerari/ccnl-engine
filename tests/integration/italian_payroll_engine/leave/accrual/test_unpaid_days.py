"""The measures of an absence without pay on a permit bucket."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from tests.knowledge.italian_payroll_engine.leave.unpaid_absence_cases import (
    accrued,
    month,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent


@pytest.mark.parametrize(
    ("last", "hours"), [(6, "3.3333"), (7, "3.1746"), (8, "3.0159")]
)
def test_the_parental_days_run_from_the_first_to_the_last(
    last: int, hours: str
) -> None:
    """From Saturday 4 April: a holiday, then one and two of 21 working days."""
    leave = ParentalLeaveEvent(
        date(2026, 4, 4),
        date(2026, 4, last),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
    )
    result = month("logistica-trasporto-confetra", "3", leave)

    assert accrued(result)["rol"] == Decimal(hours)


def test_a_suspended_day_and_an_unpaid_one_both_leave_the_month() -> None:
    """Turismo, two days of April: 104 / 12 x 24/26 of the permits."""

    def off(day: int, *, suspends: bool) -> WorkEvent:
        return AbsenceEvent(
            date(2026, 4, day),
            Decimal(8),
            hourly_rate=Decimal(5),
            suspends_accrual=suspends,
        )

    events = off(8, suspends=False), off(9, suspends=True)
    found = accrued(month("turismo-federalberghi", "4", *events))

    assert found == {"ferie": Decimal("2.0833"), "rol": Decimal("8.0000")}
