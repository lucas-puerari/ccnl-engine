"""Validation of the public medical leave event and its hour measures."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from typing import TypedDict

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.medical.inputs import MedicalVisitEvent

_DAY = date(2026, 3, 10)


class _Measures(TypedDict, total=False):
    """Optional medical leave measures."""

    hours: Decimal
    used_hours: Decimal
    daily_hours: Decimal


@pytest.mark.parametrize(
    ("day", "measures", "field", "message"),
    [
        (datetime(2026, 3, 10, tzinfo=UTC), {}, "event_date", None),
        (_DAY, {"hours": Decimal(-1)}, "hours", None),
        (_DAY, {"used_hours": Decimal(-1)}, "used_hours", None),
        (_DAY, {"daily_hours": Decimal(-1)}, "daily_hours", None),
        (
            _DAY,
            {"hours": Decimal(0)},
            "hours",
            "MedicalVisitEvent.hours must be positive for hourly leave",
        ),
        (
            _DAY,
            {"daily_hours": Decimal(0)},
            "daily_hours",
            "MedicalVisitEvent.daily_hours must be positive for a full day",
        ),
        (
            _DAY,
            {"hours": Decimal(".5"), "daily_hours": Decimal(8)},
            "daily_hours",
            "MedicalVisitEvent.daily_hours is only for whole-day leave",
        ),
    ],
)
def test_invalid_visit_measures_have_structured_errors(
    day: date, measures: _Measures, field: str, message: str | None
) -> None:
    """Reject non-calendar dates, negative measures and incompatible visit modes."""
    with pytest.raises(InvalidInputError) as raised:
        MedicalVisitEvent(day, **measures)
    assert (raised.value.code, raised.value.field, raised.value.feature) == (
        "invalid_input",
        f"MedicalVisitEvent.{field}",
        "sickness",
    )
    if message is not None:
        assert str(raised.value) == message


def test_a_half_hour_visit_can_start_with_no_hours_used() -> None:
    """Half an hour is positive and zero hours previously used is valid."""
    visit = MedicalVisitEvent(_DAY, hours=Decimal(".5"), used_hours=Decimal(0))
    assert (visit.hours, visit.used_hours, visit.daily_hours) == (
        Decimal(".5"),
        Decimal(0),
        None,
    )
