"""The events of an absence an insurer pays: their days and their checks."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.inputs import (
    MaternityLeaveEvent,
    PaternityLeaveEvent,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind

if TYPE_CHECKING:
    from collections.abc import Callable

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
    assert leave.within(date(2026, 3, 30), date(2026, 3, 31)) == (
        date(2026, 3, 30),
        date(2026, 3, 31),
    )
    assert leave.within(date(2026, 5, 1), date(2026, 5, 31)) is None


def test_an_injury_is_dated_by_the_injury_day() -> None:
    """The inability is cut to the month, the injury day included."""
    injury = WorkInjuryEvent(date(2026, 3, 10), date(2026, 4, 5))

    assert injury.event_date == date(2026, 3, 10)
    assert injury.within(*_MARCH) == (date(2026, 3, 10), date(2026, 3, 31))
    assert injury.within(date(2026, 5, 1), date(2026, 5, 31)) is None


@pytest.mark.parametrize(
    ("build", "field", "feature"),
    [
        (
            lambda: MaternityLeaveEvent(date(2026, 3, 2), date(2026, 3, 1)),
            "MaternityLeaveEvent.ended_on",
            "maternity_leave",
        ),
        (
            lambda: MaternityLeaveEvent("2026-03-01", date(2026, 3, 1)),  # type: ignore[arg-type]
            "MaternityLeaveEvent.started_on",
            "maternity_leave",
        ),
        (
            lambda: WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 1)),
            "WorkInjuryEvent.ended_on",
            "workplace_injury",
        ),
        (
            lambda: WorkInjuryEvent(date(2026, 3, 2), None),  # type: ignore[arg-type]
            "WorkInjuryEvent.ended_on",
            "workplace_injury",
        ),
    ],
)
def test_an_event_ending_before_it_starts_is_rejected(
    build: Callable[[], object], field: str, feature: str
) -> None:
    """A day must be a date, and the absence must not end before it starts."""
    with pytest.raises(InvalidInputError) as info:
        build()

    assert (info.value.field, info.value.feature) == (field, feature)


def test_a_leave_ending_too_soon_names_the_day_it_is_measured_from() -> None:
    """The caller reads which two days of the event are out of order."""
    with pytest.raises(InvalidInputError, match="started_on"):
        MaternityLeaveEvent(date(2026, 3, 2), date(2026, 3, 1))


def test_a_single_maternity_day_has_inclusive_bounds() -> None:
    """The last day can coincide with the start, but pay needs a typed base."""
    first = _MARCH[0]
    leave = MaternityLeaveEvent(first, first)
    assert leave.within(*_MARCH) == (first, first)
    changes: dict[str, Any] = {"maternity_base_pay": Decimal(1800)}
    with pytest.raises(InvalidInputError) as rejected:
        replace(leave, **changes)
    assert (rejected.value.field, rejected.value.feature) == (
        "MaternityLeaveEvent.maternity_base_pay",
        "maternity_leave",
    )


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("days", ()),
        ("days", ("2026-03-01",)),
        ("days", (_MARCH[0], _MARCH[0])),
        ("paternity_base_pay", Decimal(1800)),
        ("multiple_birth", 1),
        ("days_taken_before", 25),
    ],
)
def test_paternity_rejection_identifies_the_fact(field: str, value: object) -> None:
    """Twenty-five days already used leave no room for another day."""
    leave = PaternityLeaveEvent((_MARCH[0],))
    changes: dict[str, Any] = {field: value}
    with pytest.raises(InvalidInputError) as rejected:
        replace(leave, **changes)
    assert (rejected.value.field, rejected.value.feature) == (
        f"PaternityLeaveEvent.{field}",
        "paternity_leave",
    )


def test_paternity_accepts_twenty_five_distinct_days() -> None:
    """The input ceiling includes day 25, even if a rule pays fewer days."""
    days = tuple(date(2026, 3, day) for day in range(1, 26))
    leave = PaternityLeaveEvent(days, multiple_birth=True)
    assert leave.days_within(*_MARCH) == days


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


def test_wage_year_lower_bound_and_diagnosis_normalization() -> None:
    """The input accepts the first calendar year and normalizes a diagnosis code."""
    first, last = _MARCH
    stated = {1: Decimal("52.59"), 2026: Decimal("52.60")}
    event = WorkInjuryEvent(
        first,
        last,
        contractual_wage_by_year=stated,
        serious_illness_kind="oncological",  # type: ignore[arg-type]
    )
    assert event.contractual_wage_by_year == stated
    assert event.serious_illness_kind is SeriousIllnessKind.ONCOLOGICAL


def test_the_long_absence_is_a_bool_when_stated() -> None:
    """Unstated, longer or not: a number is refused, with the field named."""
    leave = MaternityLeaveEvent(date(2026, 3, 1), date(2026, 7, 31))
    assert leave.long_absence_after_birth is None
    for stated in (True, False):
        assert replace(leave, long_absence_after_birth=stated) != leave
    changes: dict[str, Any] = {"long_absence_after_birth": 0}
    with pytest.raises(InvalidInputError) as rejected:
        replace(leave, **changes)
    field = "MaternityLeaveEvent.long_absence_after_birth"
    assert (rejected.value.field, rejected.value.feature) == (field, "maternity_leave")
    assert str(rejected.value).startswith(f"{field} must be a bool")


def test_a_leave_may_start_on_its_own_first_day() -> None:
    """Not after it: the day the top-up is counted from cannot follow."""
    day = date(2026, 3, 2)
    assert MaternityLeaveEvent(day, day, first_day_of_leave=day) is not None
    with pytest.raises(InvalidInputError) as rejected:
        MaternityLeaveEvent(day, day, first_day_of_leave=date(2026, 3, 3))
    field = "MaternityLeaveEvent.first_day_of_leave"
    assert (rejected.value.field, rejected.value.feature) == (field, "maternity_leave")
    assert str(rejected.value) == f"{field} must not follow started_on"
