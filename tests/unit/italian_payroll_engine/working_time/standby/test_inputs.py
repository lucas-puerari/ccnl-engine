"""Validation of standby events."""

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.standby.inputs import StandbyEvent, StandbyKind


@pytest.mark.parametrize(
    ("override", "field"),
    [
        ({"event_date": "invalid"}, "StandbyEvent.event_date"),
        ({"kind": "invalid"}, "StandbyEvent.kind"),
        ({"quantity": Decimal(745)}, "StandbyEvent.quantity"),
        ({"calls": -1}, "StandbyEvent.calls"),
        ({"travel_hours": Decimal(-1)}, "StandbyEvent.travel_hours"),
    ],
)
def test_invalid_event_has_structured_error(
    override: dict[str, Any], field: str
) -> None:
    """Invalid fields identify the field and the standby feature."""
    values: dict[str, Any] = {
        "event_date": date(2025, 1, 1),
        "kind": StandbyKind.HOURS,
        "quantity": Decimal(1),
    }
    values.update(override)
    with pytest.raises(InvalidInputError) as info:
        StandbyEvent(**values)
    assert info.value.field == field
    assert info.value.feature == "standby"


def test_kind_string_is_normalized_and_month_limit_is_inclusive() -> None:
    """A string kind becomes the enum and 31 days of hours are allowed."""
    event = StandbyEvent(date(2025, 1, 1), "hours", Decimal(31 * 24))  # type: ignore[arg-type]
    assert event.kind is StandbyKind.HOURS
