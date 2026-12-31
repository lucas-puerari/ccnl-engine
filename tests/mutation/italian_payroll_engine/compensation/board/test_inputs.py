"""Direct checks of the count of days without board and lodging."""

from __future__ import annotations

from datetime import UTC, date, datetime

import pytest

from italian_payroll_engine.compensation.board.inputs import BoardLodgingEvent
from italian_payroll_engine.errors import InvalidInputError


@pytest.mark.parametrize(
    ("day", "count", "field"),
    [
        (date(2024, 2, 1), 29, None),
        (date(2025, 2, 28), 28, None),
        (date(2026, 4, 30), 30, None),
        (date(2026, 3, 1), 31, None),
        (date(2026, 1, 31), 1, None),
        (date(2025, 2, 1), 29, "days"),
        (date(2026, 4, 1), 31, "days"),
        (date(2026, 3, 1), 0, "days"),
        (date(2026, 3, 1), True, "days"),
        (datetime(2026, 3, 1, tzinfo=UTC), 1, "event_date"),
    ],
)
def test_count_is_bounded_by_its_month(
    day: date, count: int, field: str | None
) -> None:
    """The limit is inclusive and follows the month, not the event's day."""
    if field is None:
        event = BoardLodgingEvent(day, count)
        assert (event.event_date, event.days) == (day, count)
    else:
        with pytest.raises(InvalidInputError) as caught:
            BoardLodgingEvent(day, count)
        assert (caught.value.code, caught.value.field, caught.value.feature) == (
            "invalid_input",
            f"BoardLodgingEvent.{field}",
            "board_lodging",
        )
