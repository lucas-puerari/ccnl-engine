"""The entry absence hours of a state are pairs of a day and its hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.competence.hours.validators import checked_hours
from italian_payroll_engine.errors import InvalidInputError

_EARLIER = (date(2026, 3, 2), Decimal(1))
_LATER = (date(2026, 3, 3), Decimal(1))


@pytest.mark.parametrize(
    ("value", "field", "message"),
    [
        pytest.param(None, "State.hours", None, id="not-a-collection"),
        pytest.param(
            (("2026-03-02",),),
            "State.hours[0]",
            "State.hours[0] must be a (day, positive hours) pair; got ('2026-03-02',)",
            id="not-a-pair",
        ),
        pytest.param((_EARLIER, _EARLIER), "State.hours", None, id="duplicate-day"),
        pytest.param((_LATER, _EARLIER), "State.hours", None, id="out-of-order"),
    ],
)
def test_invalid_hours_report_the_field_and_accrual_feature(
    value: object, field: str, message: str | None
) -> None:
    """Invalid hours point to the collection or the offending entry."""
    with pytest.raises(InvalidInputError) as refused:
        checked_hours(value, "State.hours")

    assert (refused.value.field, refused.value.feature) == (field, "accrual_state")
    if message is not None:
        assert str(refused.value) == message
