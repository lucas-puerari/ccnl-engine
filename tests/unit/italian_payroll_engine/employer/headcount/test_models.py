"""Headcount counts at least the worker being paid."""

import pytest

from italian_payroll_engine.employer.headcount.models import Headcount
from italian_payroll_engine.errors import InvalidInputError


def test_accepts_one() -> None:
    """A single employee is a valid headcount."""
    assert Headcount(1).value == 1


@pytest.mark.parametrize(
    ("value", "message"),
    [
        (0, "must be an int >= 1"),
        (-1, "must be an int >= 1"),
        (True, "must be an int"),
        (1.5, "must be an int"),
        ("3", "must be an int"),
    ],
)
def test_rejects_invalid_headcount(value: object, message: str) -> None:
    """Invalid counts identify the employer feature and field."""
    with pytest.raises(InvalidInputError, match=message) as caught:
        Headcount(value)  # type: ignore[arg-type]
    assert caught.value.field == "Headcount.value"
    assert caught.value.feature == "employer"
