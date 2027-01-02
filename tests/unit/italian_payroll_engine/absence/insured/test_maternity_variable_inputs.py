"""The variable pay a maternity leave states is checked when it is built."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import MaternityLeaveEvent, MaternityVariablePay

_PAY = MaternityVariablePay("work_performed", Decimal(100))


@pytest.mark.parametrize(
    ("field", "value"), [("kind", "bonus"), ("monthly_amount", Decimal("-0.01"))]
)
def test_variable_pay_rejection_identifies_the_fact(field: str, value: object) -> None:
    """Only named kinds and nonnegative amounts are accepted."""
    changes: dict[str, Any] = {field: value}
    with pytest.raises(InvalidInputError) as rejected:
        replace(_PAY, **changes)
    assert (rejected.value.field, rejected.value.feature) == (
        f"MaternityVariablePay.{field}",
        "maternity_leave",
    )


@pytest.mark.parametrize("variable_pay", [[_PAY], ("work_performed",)])
def test_the_rejection_names_the_type_to_build(variable_pay: object) -> None:
    """A list or a bare kind: the caller reads the class the tuple holds."""
    leave = MaternityLeaveEvent(date(2026, 3, 1), date(2026, 7, 31))
    changes: dict[str, Any] = {"variable_pay": variable_pay}
    with pytest.raises(InvalidInputError, match=MaternityVariablePay.__name__):
        replace(leave, **changes)


@pytest.mark.parametrize(
    "variable_pay",
    [[_PAY], ("work_performed",), (_PAY, _PAY)],
    ids=["a_list", "not_the_type", "a_kind_twice"],
)
def test_the_variable_pay_is_a_tuple_of_distinct_kinds(
    variable_pay: object,
) -> None:
    """A tuple of MaternityVariablePay, one per kind."""
    leave = MaternityLeaveEvent(date(2026, 3, 1), date(2026, 7, 31))
    changes: dict[str, Any] = {"variable_pay": variable_pay}
    with pytest.raises(InvalidInputError) as rejected:
        replace(leave, **changes)
    assert (rejected.value.field, rejected.value.feature) == (
        "MaternityLeaveEvent.variable_pay",
        "maternity_leave",
    )
