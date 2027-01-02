"""Hours of a day worked before an overtime event of the run.

10 March 2026 is a Tuesday, 15 March a Sunday.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.working_time.overtime.day.rules import (
    DayEvents,
    daily_hours_before,
    daily_overtime_before,
    follows_night_shift,
    shift_known,
)
from italian_payroll_engine.working_time.types import ShiftKind

_DAY = date(2026, 3, 10)
_SUNDAY = date(2026, 3, 15)


def _event(
    hours: str,
    kind: OvertimeKind = OvertimeKind.WEEKDAY,
    day: date = _DAY,
    before: str | None = None,
) -> OvertimeEvent:
    stated = None if before is None else Decimal(before)
    return OvertimeEvent(day, Decimal(hours), kind=kind, daily_hours_before=stated)


def test_the_events_of_a_day_are_counted_in_their_order() -> None:
    """1.5 h, 2 h and 2 h: the three start at 0, 1.5 and 3.5 hours.

    The last two are equal: each keeps its own place.
    """
    events = (_event("1.5"), _event("2"), _event("2"))
    assert [daily_overtime_before(e, events) for e in events] == [
        Decimal(0),
        Decimal("1.5"),
        Decimal("3.5"),
    ]


def test_another_date_does_not_count() -> None:
    """The hours of the day before leave the event at the start of its day."""
    event = _event("2")
    assert daily_overtime_before(event, (_event("3", day=date(2026, 3, 9)), event)) == 0


@pytest.mark.parametrize(
    ("kind", "before"),
    [
        (OvertimeKind.WEEKDAY, 2),
        (OvertimeKind.NIGHT, 2),
        (OvertimeKind.HOLIDAY, 2),
        (OvertimeKind.HOLIDAY_COMPENSATORY_REST, 2),
        (OvertimeKind.REST_DAY, 2),
        (OvertimeKind.SATURDAY, 2),
        (OvertimeKind.SUNDAY, 2),
        (OvertimeKind.NIGHT_HOLIDAY, 2),
        (OvertimeKind.NIGHT_HOLIDAY_COMPENSATORY_REST, 2),
        (OvertimeKind.NIGHT_SUNDAY, 2),
        (OvertimeKind.SUPPLEMENTARY, 0),
        (OvertimeKind.ELASTIC_PLACEMENT, 0),
        (OvertimeKind.ELASTIC_INCREASE, 0),
        (OvertimeKind.MULTIWEEK, 0),
        (OvertimeKind.MULTIWEEK_SATURDAY, 0),
        (OvertimeKind.MULTIWEEK_SUDDEN, 0),
        (OvertimeKind.MULTIWEEK_SUDDEN_SATURDAY, 0),
        (OvertimeKind.MOVED_HOURS, 0),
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
    assert daily_overtime_before(event, (_event("2", kind), event)) == before


@pytest.mark.parametrize(("hours", "before"), [("22", 22), ("22.5", None)])
def test_a_date_with_more_than_24_hours_is_not_a_day(
    hours: str, before: int | None
) -> None:
    """24 hours are a day; 24.5 a total of the month put on one date."""
    event = _event("2")
    assert daily_overtime_before(event, (_event(hours), event)) == before


def test_an_event_outside_the_run_has_no_position() -> None:
    """An equal event is not the event: its place is not known."""
    assert daily_overtime_before(_event("2"), (_event("2"),)) is None


def _worked(
    *events: OvertimeEvent,
    holiday: tuple[HolidayWorkEvent, ...] = (),
    rest_day: Weekday | None = Weekday.SUNDAY,
) -> list[Decimal | None]:
    day = DayEvents(events, holiday, rest_day)
    return [daily_hours_before(e, day) for e in events]


def test_the_stated_hours_place_the_event_and_the_next_ones_of_its_date() -> None:
    """8 h stated and 1.5 h: the next event starts at 9.5, the one after at 7.

    The last states its own hours; the event before the first statement and
    the one of another date have no position.
    """
    events = (
        _event("1"),
        _event("1.5", before="8"),
        _event("3", day=date(2026, 3, 11)),
        _event("2"),
        _event("1", before="7"),
    )
    assert _worked(*events) == [None, 8, None, Decimal("9.5"), 7]


def test_the_supplementary_hours_say_nothing_of_the_day() -> None:
    """Hours of a kind out of the count neither state nor add the hours."""
    extra = _event("2", OvertimeKind.SUPPLEMENTARY, before="6")
    assert _worked(extra, _event("1")) == [None, None]
    assert _worked(_event("1", before="8"), extra, _event("1")) == [8, None, 9]


@pytest.mark.parametrize(
    ("kind", "day", "rest_day", "expected"),
    [
        (OvertimeKind.NIGHT_HOLIDAY, _SUNDAY, Weekday.SUNDAY, [0, 3]),
        (OvertimeKind.REST_DAY, _DAY, Weekday.SUNDAY, [0, 3]),
        (OvertimeKind.REST_DAY, _DAY, None, [0, 3]),
        (OvertimeKind.NIGHT_HOLIDAY, _SUNDAY, Weekday.MONDAY, [None, None]),
        (OvertimeKind.NIGHT_HOLIDAY, _SUNDAY, None, [None, None]),
        (OvertimeKind.NIGHT_HOLIDAY, _DAY, Weekday.SUNDAY, [None, None]),
        (OvertimeKind.SUNDAY, _SUNDAY, Weekday.SUNDAY, [None, None]),
        (OvertimeKind.NIGHT_SUNDAY, _SUNDAY, Weekday.SUNDAY, [None, None]),
        (OvertimeKind.WEEKDAY, _SUNDAY, Weekday.SUNDAY, [None, None]),
    ],
    ids=[
        "rest-at-night",
        "rest",
        "rest-unknown",
        "other-rest",
        "unknown",
        "tuesday",
        "ordinary-sunday",
        "ordinary-sunday-night",
        "stated-as-weekday",
    ],
)
def test_the_overtime_of_a_rest_day_is_all_its_work(
    kind: OvertimeKind, day: date, rest_day: Weekday | None, expected: list[int | None]
) -> None:
    """3 h and 2 h on the rest day start at 0 and 3; another day is unknown."""
    events = (_event("3", kind, day), _event("2", kind, day))
    assert _worked(*events, rest_day=rest_day) == expected


def test_the_holiday_work_of_the_rest_day_comes_first() -> None:
    """8 h of holiday work: the overtime starts at 8; another date adds none."""
    event = _event("2", OvertimeKind.REST_DAY, _SUNDAY)
    work = HolidayWorkEvent(_SUNDAY, hours=Decimal(8))
    other = HolidayWorkEvent(date(2026, 3, 8), hours=Decimal(5))
    assert _worked(event, holiday=(work, other)) == [8]


@pytest.mark.parametrize(
    "work",
    [
        (HolidayWorkEvent(_SUNDAY, Decimal(50)),),
        (
            HolidayWorkEvent(_SUNDAY, hours=Decimal(8)),
            HolidayWorkEvent(_SUNDAY, hours=Decimal(4)),
        ),
    ],
    ids=["no-hours", "two-events"],
)
def test_holiday_work_that_does_not_say_its_hours_places_nothing(
    work: tuple[HolidayWorkEvent, ...],
) -> None:
    """An amount alone, or two events that may be the same hours."""
    assert _worked(_event("2", OvertimeKind.REST_DAY, _SUNDAY), holiday=work) == [None]


@pytest.mark.parametrize(("before", "expected"), [("22", 22), ("22.5", None)])
def test_a_day_ends_at_24_hours_worked(before: str, expected: int | None) -> None:
    """22 h before 2 h are a day; 22.5 are not."""
    assert _worked(_event("2", before=before)) == [expected]


def test_a_total_of_the_month_on_one_date_places_nothing() -> None:
    """25 h of overtime are not a day, whatever the event states."""
    assert _worked(_event("25"), _event("1", before="8")) == [None, None]


_NIGHT = ShiftKind.NIGHT


@pytest.mark.parametrize(
    ("shift_day", "hours", "kind", "follows"),
    [
        (_DAY, "8", _NIGHT, True),
        (_DAY - timedelta(days=1), "8", _NIGHT, True),
        (_DAY - timedelta(days=2), "8", _NIGHT, False),
        (_DAY + timedelta(days=1), "8", _NIGHT, False),
        (_DAY, "7", _NIGHT, False),
        (_DAY, "80", _NIGHT, False),
        (_DAY, "8", ShiftKind.DAY, False),
        (_DAY, "8", None, False),
    ],
)
def test_the_overtime_added_to_a_night_shift(
    shift_day: date, hours: str, kind: ShiftKind | None, follows: bool
) -> None:
    """A night shift of 8 hours, of the date or of the evening before."""
    shift = ShiftWorkEvent(shift_day, Decimal(0), Decimal(hours), kind)
    day = DayEvents(shifts=(shift,))

    assert follows_night_shift(_event("2"), day, Decimal(8)) is follows
    assert follows_night_shift(_event("2"), day, None)


def test_no_shift_stated_is_no_night_shift() -> None:
    """Without the shift work of the run the overtime follows none."""
    assert not follows_night_shift(_event("2"), DayEvents(), Decimal(8))


@pytest.mark.parametrize(
    ("shift_day", "hours", "kind", "known"),
    [
        (_DAY, "8", ShiftKind.DAY, True),
        (_DAY - timedelta(days=1), "24", _NIGHT, True),
        (_DAY, "80", _NIGHT, False),
        (_DAY, "8", None, False),
        (_DAY, None, _NIGHT, False),
        (_DAY - timedelta(days=2), "8", _NIGHT, False),
    ],
)
def test_the_shift_of_the_day_is_known(
    shift_day: date, hours: str | None, kind: ShiftKind | None, known: bool
) -> None:
    """One shift with its kind and hours, not a total of the month."""
    worked = None if hours is None else Decimal(hours)
    shift = ShiftWorkEvent(shift_day, Decimal(0), worked, kind)

    assert shift_known(_event("2"), DayEvents(shifts=(shift,))) is known
