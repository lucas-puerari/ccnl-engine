"""Direct validation of certified cash-desk durations."""

from decimal import Decimal
from typing import cast

import pytest

from italian_payroll_engine.compensation.presence.inputs import validate_duty_days
from italian_payroll_engine.errors import InvalidInputError


@pytest.mark.parametrize(
    "days",
    [
        ((Decimal(1), Decimal(2)),) * 32,
        ((1, Decimal(2)),),
        ((Decimal(1), 2),),
        ((Decimal("Infinity"), Decimal(2)),),
        ((Decimal(1), Decimal("Infinity")),),
        ((Decimal(-1), Decimal(2)),),
        ((Decimal(1), Decimal(0)),),
        ((Decimal(3), Decimal(2)),),
        ((Decimal(0), Decimal(0)),),
        ((Decimal("NaN"), Decimal(2)),),
        ((Decimal(1), Decimal("NaN")),),
        ((Decimal(1), Decimal(2)), (Decimal(3), Decimal(2))),
        ((Decimal(1), Decimal(2), Decimal(3)),),
        ((Decimal(1),),),
        (Decimal(1),),
        ([Decimal(1), Decimal(2)],),
        [(Decimal(1), Decimal(2))],
        1.5,
        object(),
        True,
    ],
)
def test_rejects_each_invalid_duration_alone(days: object) -> None:
    """The field and feature identify the rejected employer fact."""
    with pytest.raises(InvalidInputError) as caught:
        validate_duty_days(
            cast("tuple[tuple[Decimal, Decimal], ...]", days), owner="PeriodFacts"
        )
    assert str(caught.value) == (
        "PeriodFacts.cash_duty_days must contain at most 31 valid daily durations"
    )
    assert caught.value.field == "PeriodFacts.cash_duty_days"
    assert caught.value.feature == "presence_allowances"


@pytest.mark.parametrize(
    "days",
    [None, (), ((Decimal(0), Decimal(1)),) * 31, ((Decimal(2), Decimal(2)),)],
)
def test_accepts_limits(days: tuple[tuple[Decimal, Decimal], ...] | None) -> None:
    """Zero hours, 31 days and a whole day are valid."""
    validate_duty_days(days, owner="PeriodFacts")
