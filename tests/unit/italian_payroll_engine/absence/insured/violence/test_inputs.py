"""Direct checks of mixed daily and hourly protection leave inputs."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.absence.insured.violence.inputs import (
    GenderViolenceLeaveEvent,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase

_FIRST, _SECOND, _LAST = date(2026, 3, 30), date(2026, 3, 31), date(2026, 4, 2)
_DATES = tuple(_FIRST + timedelta(days=n) for n in range(367))
_HOURLY = tuple(LeaveHours(day, Decimal(4)) for day in _DATES)


@pytest.mark.parametrize(
    ("changes", "field", "message"),
    [
        ({"days": ()}, "days", "GenderViolenceLeaveEvent holds no day of leave"),
        (
            {"days": [_FIRST]},
            "days",
            "GenderViolenceLeaveEvent.days must be a tuple of at most 366",
        ),
        (
            {"hours": [_HOURLY[0]]},
            "hours",
            "GenderViolenceLeaveEvent.hours must be a tuple of at most 366",
        ),
        (
            {"days": _DATES},
            "days",
            "GenderViolenceLeaveEvent.days must be a tuple of at most 366",
        ),
        (
            {"days": (), "hours": _HOURLY},
            "hours",
            "GenderViolenceLeaveEvent.hours must be a tuple of at most 366",
        ),
        ({"days": (datetime(2026, 3, 30, tzinfo=UTC),)}, "days", None),
        (
            {"days": (_SECOND, _FIRST)},
            "days",
            "GenderViolenceLeaveEvent.days must be in order, each day once",
        ),
        (
            {"days": (_FIRST, _FIRST)},
            "days",
            "GenderViolenceLeaveEvent.days must be in order, each day once",
        ),
        ({"hours": ("days",)}, "hours", None),
        (
            {"hours": (_HOURLY[2], _HOURLY[1])},
            "hours",
            "GenderViolenceLeaveEvent.hours must be in order, each day once",
        ),
        (
            {"hours": (_HOURLY[1], _HOURLY[1])},
            "hours",
            "GenderViolenceLeaveEvent.hours must be in order, each day once",
        ),
        (
            {"hours": (_HOURLY[0], _HOURLY[1])},
            "hours",
            "GenderViolenceLeaveEvent: a day is both whole and by the hour",
        ),
        ({"violence_base_pay": 1}, "violence_base_pay", None),
        ({"days_taken_before": Decimal("-.5")}, "days_taken_before", None),
        (
            {"days_taken_before": Decimal(".25")},
            "days_taken_before",
            "GenderViolenceLeaveEvent.days_taken_before must count whole or half days",
        ),
    ],
)
def test_invalid_inputs_name_the_field(
    changes: dict[str, object], field: str, message: str | None
) -> None:
    """Both sets of dates must be valid, ordered and disjoint."""
    default: dict[str, object] = {"days": (_FIRST,), **changes}
    with pytest.raises(InvalidInputError) as caught:
        GenderViolenceLeaveEvent(**default)  # type: ignore[arg-type]
    assert (caught.value.code, caught.value.field, caught.value.feature) == (
        "invalid_input",
        f"GenderViolenceLeaveEvent.{field}",
        "gender_violence_leave",
    )
    if message is not None:
        assert str(caught.value) == message


def test_entry_limits_include_the_366th_day() -> None:
    """Either mode alone may carry the full number of entries."""
    assert GenderViolenceLeaveEvent(days=_DATES[:366]).all_days == _DATES[:366]
    assert GenderViolenceLeaveEvent(hours=_HOURLY[:366]).all_days == _DATES[:366]


@pytest.mark.parametrize(
    ("first", "last", "expected"),
    [
        (_FIRST, _LAST, (_FIRST, _LAST)),
        (_SECOND, _SECOND, (_SECOND, _SECOND)),
        (date(2026, 4, 1), _LAST, (_LAST, _LAST)),
        (date(2026, 4, 1), date(2026, 4, 1), None),
        (_LAST, _FIRST, None),
    ],
)
def test_mixed_leave_span(
    first: date, last: date, expected: tuple[date, date] | None
) -> None:
    """The endpoints can come from either mode; a gap contains no leave."""
    base = InpsSicknessBase(Decimal(1200), Decimal(0))
    event = GenderViolenceLeaveEvent(
        days=(_SECOND,),
        hours=(_HOURLY[0], LeaveHours(_LAST, Decimal(2))),
        violence_base_pay=base,
        days_taken_before=Decimal("1.5"),
    )
    assert event.all_days == (_FIRST, _SECOND, _LAST)
    assert (event.event_date, event.started_on, event.ended_on) == (
        _FIRST,
        _FIRST,
        _LAST,
    )
    assert (event.violence_base_pay, event.days_taken_before) == (base, Decimal("1.5"))
    assert event.within(first, last) == expected
