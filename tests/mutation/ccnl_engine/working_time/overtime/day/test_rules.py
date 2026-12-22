"""Overtime hours of a day worked before an event of the run."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.event.facade import OvertimeEvent, OvertimeKind
from ccnl_engine.working_time.overtime.day.rules import daily_hours_before

_DAY = date(2026, 3, 10)


def _event(
    hours: str, kind: OvertimeKind = OvertimeKind.WEEKDAY, day: date = _DAY
) -> OvertimeEvent:
    return OvertimeEvent(day, Decimal(hours), kind=kind)


def test_the_events_of_a_day_are_counted_in_their_order() -> None:
    """1.5 h, 2 h and 2 h: the three start at 0, 1.5 and 3.5 hours.

    The last two are equal: each keeps its own place.
    """
    events = (_event("1.5"), _event("2"), _event("2"))
    assert [daily_hours_before(e, events) for e in events] == [
        Decimal(0),
        Decimal("1.5"),
        Decimal("3.5"),
    ]


def test_another_date_does_not_count() -> None:
    """The hours of the day before leave the event at the start of its day."""
    event = _event("2")
    assert daily_hours_before(event, (_event("3", day=date(2026, 3, 9)), event)) == 0


@pytest.mark.parametrize(
    ("kind", "before"),
    [
        (OvertimeKind.WEEKDAY, 2),
        (OvertimeKind.NIGHT, 2),
        (OvertimeKind.HOLIDAY, 2),
        (OvertimeKind.REST_DAY, 2),
        (OvertimeKind.SATURDAY, 2),
        (OvertimeKind.SUNDAY, 2),
        (OvertimeKind.NIGHT_HOLIDAY, 2),
        (OvertimeKind.NIGHT_SUNDAY, 2),
        (OvertimeKind.SUPPLEMENTARY, 0),
        (OvertimeKind.ELASTIC_PLACEMENT, 0),
        (OvertimeKind.ELASTIC_INCREASE, 0),
        (OvertimeKind.MULTIWEEK, 0),
        (OvertimeKind.MULTIWEEK_SATURDAY, 0),
        (OvertimeKind.MULTIWEEK_SUDDEN, 0),
        (OvertimeKind.MULTIWEEK_SUDDEN_SATURDAY, 0),
        (OvertimeKind.RECOVERY_COURSE, 0),
        (OvertimeKind.EXTRA_TEACHING, 0),
        (OvertimeKind.EXTRA_NON_TEACHING, 0),
    ],
)
def test_every_kind_of_overtime_counts_and_no_other_hour(
    kind: OvertimeKind, before: int
) -> None:
    """Two hours of ``kind`` before a night hour of the same day."""
    event = _event("1", OvertimeKind.NIGHT)
    assert daily_hours_before(event, (_event("2", kind), event)) == before


@pytest.mark.parametrize(("hours", "before"), [("22", 22), ("22.5", None)])
def test_a_date_with_more_than_24_hours_is_not_a_day(
    hours: str, before: int | None
) -> None:
    """24 hours are a day; 24.5 a total of the month put on one date."""
    event = _event("2")
    assert daily_hours_before(event, (_event(hours), event)) == before


def test_an_event_outside_the_run_has_no_position() -> None:
    """An equal event is not the event: its place is not known."""
    assert daily_hours_before(_event("2"), (_event("2"),)) is None
