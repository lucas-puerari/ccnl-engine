"""The events of an absence an insurer pays: their days and their checks."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.inputs import (
    MaternityLeaveEvent,
    PaternityLeaveEvent,
)
from italian_payroll_engine.errors import InvalidInputError

_MARCH = (date(2026, 3, 1), date(2026, 3, 31))


def test_a_leave_is_dated_by_its_first_day() -> None:
    """The run allocates the leave by the day it starts."""
    leave = MaternityLeaveEvent(date(2026, 2, 20), date(2026, 7, 19))

    assert leave.event_date == date(2026, 2, 20)
    assert leave.within(*_MARCH) == _MARCH


def test_a_paternity_leave_is_dated_by_its_first_day() -> None:
    """Its days are cut to the month."""
    leave = PaternityLeaveEvent((
        date(2026, 3, 30),
        date(2026, 3, 31),
        date(2026, 4, 1),
    ))

    assert leave.event_date == date(2026, 3, 30)
    assert leave.days_within(*_MARCH) == (date(2026, 3, 30), date(2026, 3, 31))


def test_an_injury_is_dated_by_the_injury_day() -> None:
    """The inability is cut to the month, the injury day included."""
    injury = WorkInjuryEvent(date(2026, 3, 10), date(2026, 4, 5))

    assert injury.event_date == date(2026, 3, 10)
    assert injury.within(*_MARCH) == (date(2026, 3, 10), date(2026, 3, 31))
    assert injury.within(date(2026, 5, 1), date(2026, 5, 31)) is None


@pytest.mark.parametrize(
    ("build", "field"),
    [
        (
            lambda: MaternityLeaveEvent(date(2026, 3, 2), date(2026, 3, 1)),
            "MaternityLeaveEvent.ended_on",
        ),
        (
            lambda: MaternityLeaveEvent("2026-03-01", date(2026, 3, 1)),  # type: ignore[arg-type]
            "MaternityLeaveEvent.started_on",
        ),
        (
            lambda: WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 1)),
            "WorkInjuryEvent.ended_on",
        ),
        (
            lambda: WorkInjuryEvent(date(2026, 3, 2), None),  # type: ignore[arg-type]
            "WorkInjuryEvent.ended_on",
        ),
    ],
)
def test_an_event_ending_before_it_starts_is_rejected(
    build: object, field: str
) -> None:
    """A day must be a date, and the absence must not end before it starts."""
    with pytest.raises(InvalidInputError) as info:
        build()  # type: ignore[operator]

    assert info.value.field == field


@pytest.mark.parametrize("days", [-1, "3", 1.5], ids=["negative", "text", "float"])
def test_the_days_of_a_disease_before_are_counted(days: object) -> None:
    """A whole number from zero, or nothing for an injury."""
    first, last = _MARCH
    with pytest.raises(InvalidInputError) as info:
        WorkInjuryEvent(first, last, disease_days_before=days)  # type: ignore[arg-type]
    assert info.value.field == "WorkInjuryEvent.disease_days_before"
    assert WorkInjuryEvent(first, last).disease_days_before is None
    assert WorkInjuryEvent(first, last, disease_days_before=0).disease_days_before == 0


@pytest.mark.parametrize("days", [-1, "3", 1.5], ids=["negative", "text", "float"])
def test_the_days_topped_up_in_the_year_are_counted(days: object) -> None:
    """A whole number from zero; not stated by default."""
    first, last = _MARCH
    with pytest.raises(InvalidInputError) as info:
        WorkInjuryEvent(first, last, top_up_days_in_year=days)  # type: ignore[arg-type]
    assert info.value.field == "WorkInjuryEvent.top_up_days_in_year"
    assert info.value.feature == "workplace_injury"
    assert WorkInjuryEvent(first, last).top_up_days_in_year is None
    assert WorkInjuryEvent(first, last, top_up_days_in_year=0).top_up_days_in_year == 0


@pytest.mark.parametrize(
    "wages",
    [
        {},
        [2026],
        {"2026": Decimal(50)},
        {2026: 50},
        {2026: Decimal(0)},
        {0: Decimal(1)},
    ],
    ids=["none", "a-list", "text-year", "no-decimal", "no-wage", "year-zero"],
)
def test_the_wages_of_the_years_are_amounts(wages: object) -> None:
    """A year mapped to a wage above zero."""
    first, last = _MARCH
    with pytest.raises(
        InvalidInputError, match=r"WorkInjuryEvent\.contractual_wage_by_year"
    ) as info:
        WorkInjuryEvent(first, last, contractual_wage_by_year=wages)  # type: ignore[arg-type]
    assert info.value.field is not None
    assert info.value.field.startswith("WorkInjuryEvent.contractual_wage_by_year")
    assert info.value.feature == "workplace_injury"
    stated = {2026: Decimal("52.59")}
    event = WorkInjuryEvent(first, last, contractual_wage_by_year=stated)
    assert event.contractual_wage_by_year == stated
