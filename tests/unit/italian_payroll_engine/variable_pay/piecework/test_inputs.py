"""Validation of the facts of a piecework event."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.piecework.inputs import PieceworkEvent


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"event_date": "2026-01-01"}, "event_date"),
        ({"hours": Decimal(0)}, "hours"),
        ({"profit": Decimal(-1)}, "profit"),
        ({"average_profit": Decimal(-1)}, "average_profit"),
        ({"already_paid": Decimal(-1)}, "already_paid"),
        ({"guarantee": "other"}, "guarantee"),
        ({"guarantee": "settling"}, "average_profit"),
    ],
)
def test_invalid_facts_identify_field_and_feature(
    changes: dict[str, object], field: str
) -> None:
    """Invalid facts identify both the field and the piecework capability."""
    values = {
        "event_date": date(2026, 1, 1),
        "hours": Decimal(1),
        "profit": Decimal(0),
        **changes,
    }
    with pytest.raises(InvalidInputError) as error:
        PieceworkEvent(**values)  # type: ignore[arg-type]
    assert (error.value.field, error.value.feature) == (
        f"PieceworkEvent.{field}",
        "piecework",
    )


def test_job_settled_at_end_can_exceed_monthly_hours() -> None:
    """A whole job can cover more than the 744 hours of one month."""
    event = PieceworkEvent(
        date(2026, 1, 1), Decimal(745), Decimal(0), already_paid=Decimal(0)
    )
    assert event.hours == Decimal(745)


def test_zero_already_paid_is_valid() -> None:
    """A job may have no earlier advances."""
    event = PieceworkEvent(
        date(2026, 1, 1), Decimal(1), Decimal(0), already_paid=Decimal(0)
    )
    assert event.already_paid == Decimal(0)
