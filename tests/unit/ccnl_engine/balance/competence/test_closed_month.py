"""A closed month: a first day, hours not negative, distinct and in order."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.competence.models import EmploymentAccrualState
from ccnl_engine.balance.competence.month.models import ClosedMonth
from ccnl_engine.errors import InvalidInputError

_MAY, _JUNE = date(2026, 5, 1), date(2026, 6, 1)


@pytest.mark.parametrize(
    ("month", "hours", "commissions", "path"),
    [
        (date(2026, 5, 2), None, None, "ClosedMonth.month"),
        ("2026-05", None, None, "ClosedMonth.month"),
        (_MAY, Decimal(-1), None, "ClosedMonth.ordinary_hours"),
        (_MAY, None, Decimal(-1), "ClosedMonth.commissions"),
    ],
)
def test_a_month_that_cannot_be_is_rejected(
    month: object, hours: Decimal | None, commissions: Decimal | None, path: str
) -> None:
    """The error names the field."""
    with pytest.raises(InvalidInputError) as caught:
        ClosedMonth(month, hours, commissions)  # type: ignore[arg-type]
    assert caught.value.field == path
    assert caught.value.feature == "accrual_state"


@pytest.mark.parametrize("months", [(_JUNE, _MAY), (_MAY, _MAY)])
def test_the_state_wants_distinct_months_in_order(months: tuple[date, ...]) -> None:
    """Out of order, or twice the same month."""
    closed = tuple(ClosedMonth(m, Decimal(0)) for m in months)
    with pytest.raises(InvalidInputError) as caught:
        EmploymentAccrualState(closed_months=closed)
    assert caught.value.field == "EmploymentAccrualState.closed_months"
    ordered = tuple(sorted(set(closed), key=lambda m: m.month))
    assert EmploymentAccrualState(closed_months=ordered).closed_months == ordered
