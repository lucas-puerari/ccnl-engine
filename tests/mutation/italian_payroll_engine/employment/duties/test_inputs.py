"""Boundary and structured-error checks for higher duties."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.employment.duties.inputs import (
    HigherDuties,
    check_higher_duties,
)
from italian_payroll_engine.errors import InvalidInputError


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
