"""Validation of a flexibility programme week."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.flexibility.inputs import FlexibilityWeekEvent


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"event_date": "2026-03-09"}, "event_date"),
        ({"hours_worked": Decimal(0)}, "hours_worked"),
        ({"hours_worked": Decimal(-1)}, "hours_worked"),
        ({"programme_hours": Decimal(0)}, "programme_hours"),
        ({"programme_high_months": 0}, "programme_high_months"),
        ({"programme_high_months": 13}, "programme_high_months"),
    ],
)
def test_invalid_week_fields_report_their_path_and_feature(
    changes: dict[str, object], field: str
) -> None:
    """Dates and strictly positive hours are validated with their context."""
    values: dict[str, object] = {
        "event_date": date(2026, 3, 9),
        "hours_worked": Decimal(40),
        **changes,
    }
    with pytest.raises(InvalidInputError) as error:
        FlexibilityWeekEvent(**values)  # type: ignore[arg-type]
    assert error.value.field == f"FlexibilityWeekEvent.{field}"
    assert error.value.feature == "leave"


@pytest.mark.parametrize("months", [1, 12])
def test_the_high_months_run_from_one_to_twelve(months: int) -> None:
    """A year has twelve months; both ends are accepted."""
    week = FlexibilityWeekEvent(
        date(2026, 3, 9), Decimal(40), programme_high_months=months
    )
    assert week.programme_high_months == months
