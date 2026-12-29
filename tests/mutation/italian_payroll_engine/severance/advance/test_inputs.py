"""The day and the amount of an advance, checked on construction."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import TerminationTFREvent, TfrAdvanceEvent
from italian_payroll_engine.severance.advance.validators import tfr_advance_errors

_DAY = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("day", "amount", "field"),
    [
        ("2026-03-10", Decimal(1), "TfrAdvanceEvent.event_date"),
        (_DAY, Decimal(0), "TfrAdvanceEvent.amount"),
        (_DAY, Decimal(-1), "TfrAdvanceEvent.amount"),
        (_DAY, 700, "TfrAdvanceEvent.amount"),
        (_DAY, Decimal("0.001"), "TfrAdvanceEvent.amount"),
    ],
)
def test_an_invalid_advance_is_rejected(
    day: object, amount: object, field: str
) -> None:
    """No date, no amount above zero, a non-Decimal or a sub-cent one."""
    with pytest.raises(InvalidInputError) as raised:
        TfrAdvanceEvent(day, amount)  # type: ignore[arg-type]
    assert raised.value.field == field
    assert raised.value.feature == "termination_tfr"


def test_a_part_of_a_cent_is_named() -> None:
    """The error says what is accepted and what was given."""
    with pytest.raises(InvalidInputError) as raised:
        TfrAdvanceEvent(_DAY, Decimal("1.001"))
    assert str(raised.value) == (
        "TfrAdvanceEvent.amount must be an amount with at most two decimals; "
        "got Decimal('1.001')"
    )


def test_a_cent_is_an_advance() -> None:
    """The smallest amount in cents."""
    assert TfrAdvanceEvent(_DAY, Decimal("0.01")).amount == Decimal("0.01")


@pytest.mark.parametrize(
    ("ended", "day", "fits"),
    [
        (None, date(2026, 3, 1), True),
        (None, date(2026, 2, 28), False),
        (None, date(2030, 1, 1), True),
        (date(2026, 3, 31), date(2026, 3, 31), True),
        (date(2026, 3, 31), date(2026, 4, 1), False),
    ],
)
def test_an_advance_is_paid_during_the_employment(
    ended: date | None, day: date, fits: bool
) -> None:
    """From the first to the last day, both included."""
    cause = None if ended is None else TerminationCause.RESIGNATION
    period = EmploymentPeriod(date(2026, 3, 1), ended, cause)
    events = (TerminationTFREvent(day), TfrAdvanceEvent(day, Decimal(1)))

    errors = tfr_advance_errors(events, period)

    assert (errors == ()) is fits
    assert tfr_advance_errors(events, None) == ()
    if not fits:
        (error,) = errors
        assert error.startswith(f"TfrAdvanceEvent of {day} is outside the employment")
