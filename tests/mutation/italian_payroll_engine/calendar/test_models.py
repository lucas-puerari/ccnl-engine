"""Validation of extra-month calendar inputs."""

from decimal import Decimal

import pytest

from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)


def test_duplicate_kind_reports_calendar_field_and_feature() -> None:
    """Duplicate schedules identify the invalid field and the calendar feature."""
    schedule = ExtraMonthSchedule(ExtraMonthKind.THIRTEENTH, "tredicesima", 12)
    with pytest.raises(InvalidInputError) as raised:
        WorkCalendar(2026, (schedule, schedule))
    assert raised.value.field == "WorkCalendar.extra_months"
    assert raised.value.feature == "calendar"
    assert str(raised.value) == (
        "duplicate extra-month kind 'thirteenth': "
        "each ExtraMonthKind may appear at most once"
    )


def test_fourteenth_alone_reports_calendar_field_and_feature() -> None:
    """A fourteenth without a thirteenth identifies the invalid calendar."""
    schedule = ExtraMonthSchedule(ExtraMonthKind.FOURTEENTH, "quattordicesima", 6)
    with pytest.raises(InvalidInputError) as raised:
        WorkCalendar(2026, (schedule,))
    assert raised.value.field == "WorkCalendar.extra_months"
    assert raised.value.feature == "calendar"
    assert str(raised.value) == (
        "a fourteenth month requires a thirteenth month: "
        "add ExtraMonthKind.THIRTEENTH to the calendar first"
    )


def test_partial_thirteenth_reports_additional_months_field_and_feature() -> None:
    """A partial thirteenth identifies the rejected entitlement."""
    with pytest.raises(InvalidInputError) as raised:
        WorkCalendar.from_additional_months(2026, Decimal("12.5"))
    assert raised.value.field == "additional_months"
    assert raised.value.feature == "calendar"
    assert str(raised.value) == (
        "additional_months=12.5 grants a partial tredicesima, "
        "which is not supported; use 12, 13 or a value up to 14"
    )
