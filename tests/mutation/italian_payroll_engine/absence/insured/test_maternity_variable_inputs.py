"""The variable pay a maternity leave states is checked when it is built."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import MaternityLeaveEvent, MaternityVariablePay

_PAY = MaternityVariablePay("work_performed", Decimal(100))


def test_an_unknown_kind_is_refused() -> None:
    """Only the kinds a clause names are accepted."""
    with pytest.raises(InvalidInputError, match="unknown maternity variable pay"):
        MaternityVariablePay("bonus", Decimal(100))  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("variable_pay", "match"),
    [
        ([_PAY], "must be a tuple of MaternityVariablePay"),
        (("work_performed",), "must be a tuple of MaternityVariablePay"),
        ((_PAY, _PAY), "kinds must be unique"),
    ],
    ids=["a_list", "not_the_type", "a_kind_twice"],
)
def test_the_variable_pay_is_a_tuple_of_distinct_kinds(
    variable_pay: object, match: str
) -> None:
    """A tuple of MaternityVariablePay, one per kind."""
    with pytest.raises(InvalidInputError, match=match):
        MaternityLeaveEvent(
            date(2026, 3, 1),
            date(2026, 7, 31),
            variable_pay=variable_pay,  # type: ignore[arg-type]
        )
