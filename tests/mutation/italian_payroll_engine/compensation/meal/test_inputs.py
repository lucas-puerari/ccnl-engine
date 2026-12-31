"""Direct checks of the count of days owed a meal."""

from __future__ import annotations

from datetime import UTC, date, datetime

import pytest

from italian_payroll_engine.compensation.meal.inputs import MealIndennityEvent
from italian_payroll_engine.errors import InvalidInputError


@pytest.mark.parametrize(
    ("day", "count", "field"),
    [
        (date(2028, 2, 1), 29, None),
        (date(2027, 2, 1), 29, "days"),
        (date(2026, 6, 30), 30, None),
        (date(2026, 6, 1), 31, "days"),
        (date(2026, 3, 1), 31, None),
        (date(2026, 3, 31), 1, None),
        (date(2026, 3, 1), 0, "days"),
        (date(2026, 3, 1), True, "days"),
        (datetime(2026, 3, 1, tzinfo=UTC), 1, "event_date"),
    ],
)
def test_count_is_bounded_by_its_month(
    day: date, count: int, field: str | None
) -> None:
    """The last permissible count follows the whole calendar month."""
    if field is None:
        event = MealIndennityEvent(day, count)
        assert (event.event_date, event.days) == (day, count)
    else:
        with pytest.raises(InvalidInputError) as caught:
            MealIndennityEvent(day, count)
        assert (caught.value.code, caught.value.field, caught.value.feature) == (
            "invalid_input",
            f"MealIndennityEvent.{field}",
            "meal_indennity",
        )
