"""Validation of a day shared by an absent teammate's crew."""

from datetime import date
from decimal import Decimal
from typing import cast

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.crew.inputs import AbsentTeammateEvent


def test_one_sharer_and_positive_pay_are_accepted() -> None:
    """The worker alone may share a positive amount for a date."""
    day = date(2025, 1, 2)
    event = AbsentTeammateEvent(day, Decimal("0.01"), 1)
    assert (event.event_date, event.absent_pay, event.sharers) == (
        day,
        Decimal("0.01"),
        1,
    )


@pytest.mark.parametrize("pay", [Decimal(0), Decimal(-1)])
def test_nonpositive_absent_pay_is_rejected(pay: Decimal) -> None:
    """The absent member's daily pay must be above zero."""
    with pytest.raises(InvalidInputError):
        AbsentTeammateEvent(date(2025, 1, 2), pay, 1)


def test_zero_sharers_is_rejected() -> None:
    """At least the worker must be counted as a sharer."""
    with pytest.raises(InvalidInputError):
        AbsentTeammateEvent(date(2025, 1, 2), Decimal(1), 0)


@pytest.mark.parametrize(
    ("day", "pay", "sharers", "field"),
    [
        (None, Decimal(1), 1, "AbsentTeammateEvent.event_date"),
        (date(2025, 1, 2), None, 1, "AbsentTeammateEvent.absent_pay"),
        (date(2025, 1, 2), Decimal(1), None, "AbsentTeammateEvent.sharers"),
    ],
)
def test_invalid_field_identifies_field_and_feature(
    day: object, pay: object, sharers: object, field: str
) -> None:
    """Invalid public inputs identify both the field and the capability."""
    with pytest.raises(InvalidInputError) as exc:
        AbsentTeammateEvent(
            cast("date", day), cast("Decimal", pay), cast("int", sharers)
        )
    assert exc.value.field == field
    assert exc.value.feature == "absent_teammate"
