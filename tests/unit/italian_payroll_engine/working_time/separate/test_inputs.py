"""Validation of work performed separately from ordinary hours."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.separate.inputs import (
    SeparateWorkEvent,
    SeparateWorkKind,
)


@pytest.mark.parametrize(
    ("overrides", "field"),
    [
        ({"event_date": "2026-01-01"}, "SeparateWorkEvent.event_date"),
        ({"hours": Decimal(0)}, "SeparateWorkEvent.hours"),
        ({"kind": "unknown"}, "SeparateWorkEvent.kind"),
        ({"time": "unknown"}, "SeparateWorkEvent.time"),
    ],
)
def test_invalid_event_has_field_and_feature(
    overrides: dict[str, object], field: str
) -> None:
    """Invalid fields identify both the field and the overtime feature."""
    values: dict[str, object] = {
        "event_date": date(2026, 1, 1),
        "hours": Decimal(1),
        "kind": SeparateWorkKind.DETACHED_OVERTIME,
        **overrides,
    }
    with pytest.raises(InvalidInputError) as caught:
        SeparateWorkEvent(**values)  # type: ignore[arg-type]
    assert caught.value.field == field
    assert caught.value.feature == "overtime"
