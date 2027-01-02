"""Tests for apprenticeship input validation."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.apprentice.inputs import Apprentice, DualHours
from italian_payroll_engine.errors import InvalidInputError


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("months_elapsed", -1),
        ("months_as_of", "2025-01-01"),
        ("initial_level", " "),
        ("track", " "),
        ("hours", "invalid"),
        ("programme", "unknown"),
        ("school_year", 0),
        ("programme_months", 0),
        ("training_ends_on", "2025-01-01"),
        ("suspension_days", [1]),
        ("suspension_days", (0,)),
        ("levels_below", -1),
        ("failed_title_extension_start_month", 0),
        ("fixed_term", 1),
        ("prior_rate", Decimal("-0.01")),
    ],
)
def test_apprentice_rejects_invalid_fields(field: str, value: object) -> None:
    """Invalid fields identify the contract feature and the rejected field."""
    arguments = {"months_elapsed": 0, field: value}
    with pytest.raises(InvalidInputError) as raised:
        Apprentice(**arguments)  # type: ignore[arg-type]
    assert raised.value.field == f"Apprentice.{field}"
    assert raised.value.feature == "contract_type"


@pytest.mark.parametrize("field", ["school", "company_training", "work"])
def test_dual_hours_rejects_negative_hours(field: str) -> None:
    """Each kind of hours is nonnegative, independently of the total."""
    hours = {"school": Decimal(2), "company_training": Decimal(2), "work": Decimal(2)}
    hours[field] = Decimal(-1)
    with pytest.raises(InvalidInputError) as raised:
        DualHours(**hours)
    assert raised.value.field == f"DualHours.{field}"
    assert raised.value.feature == "contract_type"


def test_dual_hours_rejects_zero_total() -> None:
    """At least one hour must be present."""
    with pytest.raises(InvalidInputError) as raised:
        DualHours(Decimal(0), Decimal(0), Decimal(0))
    assert raised.value.field == "DualHours total"
    assert raised.value.feature == "contract_type"


def test_optional_boundaries_are_accepted() -> None:
    """Inclusive minima and supplied optional dates and counts are retained."""
    anchor = date(2025, 1, 1)
    apprentice = Apprentice(
        months_elapsed=0,
        months_as_of=anchor,
        initial_level="A",
        school_year=1,
        programme_months=1,
        training_ends_on=anchor,
        suspension_days=(1,),
        failed_title_extension_start_month=1,
        prior_rate=Decimal(0),
    )
    assert apprentice.months_as_of == anchor
    assert apprentice.initial_level == "A"
    assert apprentice.school_year == 1
    assert apprentice.programme_months == 1
    assert apprentice.training_ends_on == anchor
    assert apprentice.suspension_days == (1,)
    assert apprentice.failed_title_extension_start_month == 1
    assert apprentice.prior_rate == Decimal(0)
