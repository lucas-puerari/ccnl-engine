"""What a PresenceWorkEvent accepts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.presence.inputs import PresenceWorkEvent

_VALID: dict[str, Any] = {
    "event_date": date(2026, 3, 10),
    "hours": Decimal(11),
    "night_hours": Decimal(8),
    "level_code": "BS",
    "rest_day_or_holiday": False,
}


def test_the_limits_are_accepted() -> None:
    """Eleven hours with none or eight at night, or eight all at night."""
    PresenceWorkEvent(**_VALID)
    PresenceWorkEvent(**{**_VALID, "night_hours": Decimal(0)})
    PresenceWorkEvent(**{**_VALID, "hours": Decimal(8)})


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("event_date", "2026-03-10", "date"),
        ("hours", Decimal(0), "hours"),
        ("hours", Decimal("11.5"), "11"),
        ("hours", 2, "Decimal"),
        ("night_hours", Decimal("-0.5"), "night_hours"),
        ("night_hours", Decimal("8.5"), "8"),
        ("night_hours", None, "night_hours"),
        ("level_code", 3, "level_code"),
        ("rest_day_or_holiday", None, "rest_day_or_holiday"),
    ],
)
def test_a_value_outside_the_limits_is_refused(
    field: str, value: object, message: str
) -> None:
    """The error names the field and the capability."""
    with pytest.raises(InvalidInputError, match=message) as raised:
        PresenceWorkEvent(**{**_VALID, field: value})
    assert raised.value.field == f"PresenceWorkEvent.{field}"
    assert raised.value.feature == "presence_work"


def test_the_night_hours_are_among_those_worked() -> None:
    """Two hours worked hold no more than two at night."""
    with pytest.raises(InvalidInputError, match="at most the 2 hours worked") as raised:
        PresenceWorkEvent(**{
            **_VALID,
            "hours": Decimal(2),
            "night_hours": Decimal("2.5"),
        })
    assert raised.value.field == "PresenceWorkEvent.night_hours"
    assert raised.value.feature == "presence_work"
