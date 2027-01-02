"""Validation of the periods on the duties of a higher level."""

from __future__ import annotations

from datetime import date, datetime

import pytest

from italian_payroll_engine.employment.duties.inputs import (
    HigherDuties,
    check_higher_duties,
)
from italian_payroll_engine.errors import InvalidInputError

_FIRST, _LAST = date(2026, 3, 10), date(2026, 3, 20)


@pytest.mark.parametrize(
    ("facts", "field"),
    [
        ({"level_code": " "}, "level_code"),
        ({"started_on": datetime(2026, 3, 10)}, "started_on"),  # noqa: DTZ001
        ({"ended_on": "2026-03-20"}, "ended_on"),
        ({"ended_on": date(2026, 3, 9)}, "ended_on"),
        ({"replaces_absent": "yes"}, "replaces_absent"),
    ],
)
def test_a_wrong_field_is_refused(facts: dict[str, object], field: str) -> None:
    """Each field is named in the error."""
    with pytest.raises(InvalidInputError, match="HigherDuties") as raised:
        HigherDuties(**{"level_code": "5", "started_on": _FIRST, **facts})  # type: ignore[arg-type]
    assert raised.value.field == f"HigherDuties.{field}"
    assert raised.value.feature == "base_salary"


@pytest.mark.parametrize(
    ("ended", "day", "covered"),
    [
        (_LAST, date(2026, 3, 9), False),
        (_LAST, _FIRST, True),
        (_LAST, _LAST, True),
        (_LAST, date(2026, 3, 21), False),
        (None, date(2027, 1, 1), True),
    ],
)
def test_the_days_of_a_period(ended: date | None, day: date, *, covered: bool) -> None:
    """Both ends are in it; one still running has no last day."""
    assert HigherDuties("5", _FIRST, ended).covers(day) is covered


@pytest.mark.parametrize("value", [42, ("5",)])
def test_invalid_period_collection_identifies_feature(value: object) -> None:
    """Both invalid collections and invalid items identify the feature."""
    with pytest.raises(InvalidInputError) as raised:
        check_higher_duties(value)
    assert raised.value.feature == "base_salary"


def test_periods_follow_each_other() -> None:
    """A period starts after the last day of the one before it."""
    one = HigherDuties("5", _FIRST, _LAST)
    next_day = HigherDuties("4", date(2026, 3, 21))

    assert check_higher_duties([one, next_day]) == (one, next_day)
    for periods in (
        (one, HigherDuties("4", _LAST)),
        (HigherDuties("5", _FIRST), next_day),
        (next_day, one),
        ("5",),
    ):
        with pytest.raises(InvalidInputError, match=r"Employment\.higher_duties"):
            check_higher_duties(periods)


def test_reversed_period_identifies_invalid_end() -> None:
    """The last day cannot precede the first, and the error identifies it."""
    with pytest.raises(InvalidInputError) as caught:
        HigherDuties("5", date(2026, 3, 10), date(2026, 3, 9))
    assert str(caught.value) == "HigherDuties.ended_on must not be before started_on"
    assert caught.value.field == "HigherDuties.ended_on"
    assert caught.value.feature == "base_salary"


def test_periods_sharing_a_day_are_rejected() -> None:
    """A new period must start strictly after the previous inclusive end."""
    first = HigherDuties("5", date(2026, 3, 10), date(2026, 3, 20))
    second = HigherDuties("4", date(2026, 3, 20))
    with pytest.raises(InvalidInputError) as caught:
        check_higher_duties((first, second))
    assert str(caught.value) == (
        "Employment.higher_duties must be in date order, each after the end of the last"
    )
    assert caught.value.field == "Employment.higher_duties"
    assert caught.value.feature == "base_salary"


def test_period_after_closed_period_is_accepted() -> None:
    """The day after a closed period is a valid start for another."""
    first = HigherDuties("5", date(2026, 3, 10), date(2026, 3, 20))
    second = HigherDuties("4", date(2026, 3, 21))
    assert check_higher_duties((first, second)) == (first, second)


def test_open_period_cannot_be_followed_by_another() -> None:
    """An open-ended period leaves no date after its end."""
    first = HigherDuties("5", date(2026, 3, 10))
    second = HigherDuties("4", date(2026, 3, 21))
    with pytest.raises(InvalidInputError):
        check_higher_duties((first, second))
