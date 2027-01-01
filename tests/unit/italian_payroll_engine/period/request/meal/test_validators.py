"""Bounds and structured errors for declared meal days."""

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.request.meal.validators import validate_meal_days


@pytest.mark.parametrize(
    ("days", "year", "name", "limit"),
    [
        pytest.param(None, 2026, None, None, id="unknown"),
        pytest.param(0, 2026, None, None, id="zero"),
        pytest.param(29, 2024, None, None, id="leap-day"),
        pytest.param(-1, 2026, None, 28, id="negative"),
        pytest.param(29, 2026, "meal_voucher_count", 28, id="over-month"),
        pytest.param(True, 2026, None, 28, id="boolean"),
    ],
)
def test_meal_days_must_fit_the_competence_month(
    days: int | None, year: int, name: str | None, limit: int | None
) -> None:
    """Unknown and zero are valid; rejections identify the field and feature."""
    field = f"PeriodCalculationRequest.{name or 'meal_benefit_days'}"
    names = () if name is None else (name,)
    if limit is None:
        validate_meal_days(days, year, 2, *names)
        return

    with pytest.raises(
        InvalidInputError, match=rf"an int >= 0 and <= {limit}"
    ) as raised:
        validate_meal_days(days, year, 2, *names)
    assert raised.value.field == field
    assert raised.value.feature == "period_request"
