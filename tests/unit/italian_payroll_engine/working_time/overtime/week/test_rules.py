"""The supplementary hours of a week before an event, Monday to Sunday.

June 2026: Monday 1, 8, 15, 22 and 29; Wednesday 1 July is in the week of 29
June.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.day.rules import DayEvents
from italian_payroll_engine.working_time.overtime.week.rules import (
    earlier_hours_unknown,
    extra_hours_before,
)

_MONDAY = date(2026, 6, 8)
_SUNDAY = date(2026, 6, 14)
_JULY = date(2026, 7, 1)


def _event(
    day: date,
    hours: str = "1",
    stated: str | None = None,
    kind: OvertimeKind = OvertimeKind.SUPPLEMENTARY,
) -> OvertimeEvent:
    return OvertimeEvent(
        day,
        Decimal(hours),
        kind=kind,
        weekly_supplementary_hours_before=None if stated is None else Decimal(stated),
    )


def _before(*events: OvertimeEvent, limit: str | None = "10") -> list[Decimal | None]:
    week = None if limit is None else Decimal(limit)
    day = DayEvents(events, supplementary_week=week)
    return [extra_hours_before(e, day) for e in events]


def test_the_events_count_by_date_then_in_their_order() -> None:
    """Listed Sunday, Monday, Monday, and the next Monday, a new week."""
    events = (
        _event(_SUNDAY),
        _event(_MONDAY, "2"),
        _event(_MONDAY, "3"),
        _event(date(2026, 6, 15)),
    )
    assert _before(*events) == [Decimal(5), Decimal(0), Decimal(2), Decimal(0)]


def test_night_and_day_supplementary_hours_share_the_week() -> None:
    """Both kinds use the same weekly count and part-time limit."""
    night = _event(_MONDAY, "4", kind=OvertimeKind.SUPPLEMENTARY_NIGHT)
    day = _event(_SUNDAY, "5")
    assert _before(night, day) == [Decimal(0), Decimal(4)]
    assert _before(night, day, limit="8") == [None, None]


def test_other_kinds_do_not_count() -> None:
    """An elastic hour of Monday is no supplementary hour."""
    elastic = _event(_MONDAY, "4", kind=OvertimeKind.ELASTIC_INCREASE)
    assert _before(elastic, _event(_SUNDAY))[1] == Decimal(0)


def test_the_overtime_counts_apart_from_the_supplementary_hours() -> None:
    """Day and night together, past what a part time leaves to the full time."""
    events = (
        _event(_MONDAY, "8", kind=OvertimeKind.WEEKDAY),
        _event(_MONDAY, "5"),
        _event(_MONDAY, "4", kind=OvertimeKind.MULTIWEEK),
        _event(_SUNDAY, "6", kind=OvertimeKind.NIGHT),
    )
    assert _before(*events, limit="10")[0::3] == [Decimal(0), Decimal(8)]
    assert _before(*events, limit="10")[1] == Decimal(0)


def test_the_stated_hours_place_the_later_events_too() -> None:
    """Two hours stated on Monday: 2, then 3 on Sunday."""
    assert _before(_event(_MONDAY, "1", "2"), _event(_SUNDAY)) == [
        Decimal(2),
        Decimal(3),
    ]


@pytest.mark.parametrize(
    ("hours", "limit", "placed"),
    [
        ("9.5", "10", True),
        ("10", "10", False),
        ("24", None, True),
        ("25", None, False),
    ],
    ids=["the-week", "past-it", "a-day", "past-a-day"],
)
def test_more_than_a_week_holds(hours: str, limit: str | None, *, placed: bool) -> None:
    """Half an hour on Monday loses its place with the total of Sunday."""
    found = _before(_event(_MONDAY, "0.5"), _event(_SUNDAY, hours), limit=limit)
    assert found == ([Decimal(0), Decimal("0.5")] if placed else [None, None])


@pytest.mark.parametrize(
    ("events", "unknown"),
    [
        ((_event(_MONDAY),), False),
        ((_event(_JULY),), True),
        ((_event(_JULY, stated="0"),), False),
        ((_event(date(2026, 6, 30)), _event(_JULY)), False),
        ((_event(_JULY, stated="1"), _event(date(2026, 7, 2))), False),
        ((_event(date(2026, 7, 2), stated="1"), _event(_JULY)), True),
        ((_event(_JULY), _event(date(2026, 7, 2))), True),
    ],
    ids=["same-month", "alone", "stated", "june", "earlier", "later", "neither"],
)
def test_a_week_begun_in_the_month_before(
    events: tuple[OvertimeEvent, ...], *, unknown: bool
) -> None:
    """The last event asks for the hours of June unless the run has them."""
    assert earlier_hours_unknown(events[-1], DayEvents(events)) is unknown
