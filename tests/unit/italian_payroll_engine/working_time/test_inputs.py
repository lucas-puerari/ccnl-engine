"""Tests for work-time event input validation."""

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    ShiftKind,
    ShiftWorkEvent,
)


@pytest.mark.parametrize(
    ("event", "arguments", "field", "feature"),
    [
        (OvertimeEvent, {"event_date": "bad"}, "event_date", "overtime"),
        (OvertimeEvent, {"hours": Decimal(0)}, "hours", "overtime"),
        (OvertimeEvent, {"hourly_rate": Decimal(0)}, "hourly_rate", "overtime"),
        (OvertimeEvent, {"multiplier": Decimal(-1)}, "multiplier", "overtime"),
        (
            OvertimeEvent,
            {"weekly_hours_before": Decimal(-1)},
            "weekly_hours_before",
            "overtime",
        ),
        (OvertimeEvent, {"banked": 1}, "banked", "overtime"),
        (NightShiftEvent, {"regular": 1}, "regular", "night_shift"),
        (NightShiftEvent, {"third_shift_week": 1}, "third_shift_week", "night_shift"),
        (NightShiftEvent, {"before_22": 1}, "before_22", "night_shift"),
        (NightShiftEvent, {"event_date": "bad"}, "event_date", "night_shift"),
        (HolidayWorkEvent, {"regular": 1}, "regular", "holiday_work"),
        (HolidayWorkEvent, {"third_shift_week": 1}, "third_shift_week", "holiday_work"),
        (HolidayWorkEvent, {"kind": "bad"}, "kind", "holiday_work"),
        (
            HolidayWorkEvent,
            {"in_periodic_shift": 1},
            "in_periodic_shift",
            "holiday_work",
        ),
        (HolidayWorkEvent, {"event_date": "bad"}, "event_date", "holiday_work"),
        (ShiftWorkEvent, {"regular": 1}, "regular", "shift_work"),
        (ShiftWorkEvent, {"kind": "bad"}, "kind", "shift_work"),
        (ShiftWorkEvent, {"event_date": "bad"}, "event_date", "shift_work"),
    ],
)
def test_invalid_event_fields(
    event: type[Any], arguments: dict[str, Any], field: str, feature: str
) -> None:
    """Invalid values identify the field and the affected feature."""
    values: dict[str, Any] = {"event_date": date(2025, 1, 1), "hours": Decimal(1)}
    values.update(arguments)
    with pytest.raises(InvalidInputError) as exc:
        event(**values)
    assert exc.value.field == f"{event.__name__}.{field}"
    assert exc.value.feature == feature


@pytest.mark.parametrize(
    ("event", "kind", "expected"),
    [
        (HolidayWorkEvent, "sunday", HolidayWorkKind.SUNDAY),
        (ShiftWorkEvent, "day", ShiftKind.DAY),
    ],
)
def test_kind_strings_are_normalized(
    event: type[Any], kind: str, expected: HolidayWorkKind | ShiftKind
) -> None:
    """Accepted string kinds are stored as enum members."""
    result = event(event_date=date(2025, 1, 1), hours=Decimal(1), kind=kind)
    assert result.kind is expected


def test_overtime_optional_decimals_may_be_absent() -> None:
    """Prior-hour counts and multipliers are optional."""
    event = OvertimeEvent(event_date=date(2025, 1, 1), hours=Decimal(1))
    assert event.multiplier is None
    assert event.weekly_hours_before is None
