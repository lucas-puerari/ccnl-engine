"""Validation of employment changes and their effective dates."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, datetime
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.change.inputs import EmploymentChange, timeline
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.inputs import Employment, Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError

_FULL_WEEK = WeeklyHours(Decimal(40))
_EMPLOYMENT = Employment(
    ccnl_id="commercio-confcommercio",
    level_code="4",
    contract_type=Permanent(),
    weekly_hours=_FULL_WEEK,
    full_time_weekly_hours=_FULL_WEEK,
)


def test_datetime_is_rejected_with_date_field_context() -> None:
    """A datetime is not a date-only effective date, despite subclassing date."""
    with pytest.raises(InvalidInputError) as caught:
        EmploymentChange(datetime(2026, 3, 1, 12), level_code="3")  # noqa: DTZ001
    assert caught.value.field == "EmploymentChange.effective_on"
    assert caught.value.feature == "employment_change"
    assert str(caught.value) == (
        "EmploymentChange.effective_on must be a date (not a datetime); "
        "got datetime.datetime(2026, 3, 1, 12, 0)"
    )


def test_empty_change_is_rejected_with_context() -> None:
    """A change must state at least one of level, hours, and category."""
    with pytest.raises(InvalidInputError) as caught:
        EmploymentChange(date(2026, 3, 1))
    assert caught.value.field == "EmploymentChange"
    assert caught.value.feature == "employment_change"
    assert str(caught.value) == (
        "an employment change must state a level, weekly hours or category"
    )


def test_change_outside_competence_year_is_rejected() -> None:
    """A 2025 change cannot be applied to the 2026 competence year."""
    change = EmploymentChange(date(2025, 3, 1), level_code="3")
    with pytest.raises(InvalidInputError) as caught:
        timeline(_EMPLOYMENT, (change,), 2026, "changes")
    assert caught.value.field == "changes[0].effective_on"
    assert caught.value.feature == "employment_change"
    assert str(caught.value) == (
        "employment change on 2025-03-01 must fall in the competence year 2026"
    )


def test_duplicate_change_date_is_rejected() -> None:
    """Changes must be strictly increasing, not merely nondecreasing."""
    changes = (
        EmploymentChange(date(2026, 3, 1), level_code="3"),
        EmploymentChange(date(2026, 3, 1), level_code="2"),
    )
    with pytest.raises(InvalidInputError) as caught:
        timeline(_EMPLOYMENT, changes, 2026, "changes")
    assert caught.value.field == "changes[1].effective_on"
    assert caught.value.feature == "employment_change"
    assert str(caught.value) == (
        "employment change on 2026-03-01 must fall after the previous change"
    )


def test_change_on_employment_start_is_rejected() -> None:
    """The first day's terms belong on the employment itself."""
    employment = replace(
        _EMPLOYMENT, employment_period=EmploymentPeriod(date(2026, 3, 1))
    )
    change = EmploymentChange(date(2026, 3, 1), level_code="3")
    with pytest.raises(InvalidInputError) as caught:
        timeline(employment, (change,), 2026, "changes")
    assert str(caught.value) == (
        "employment change on 2026-03-01 must fall after the start (2026-03-01) and "
        "within the employment period: state the terms of the first day "
        "on the employment"
    )


def test_midmonth_unchanged_level_is_rejected() -> None:
    """A midmonth change must actually change the level or weekly hours."""
    change = EmploymentChange(date(2026, 3, 15), level_code="4")
    with pytest.raises(InvalidInputError) as caught:
        timeline(_EMPLOYMENT, (change,), 2026, "changes")
    assert str(caught.value) == (
        "employment change on 2026-03-15 inside a month must change "
        "the level or the weekly hours"
    )
