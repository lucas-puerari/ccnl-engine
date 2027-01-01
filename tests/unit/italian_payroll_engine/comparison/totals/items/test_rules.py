"""Boundary and validation rules for provider payslip items."""

from decimal import Decimal

import pytest

from italian_payroll_engine.comparison.totals.items.rules import (
    ProviderItem,
)
from italian_payroll_engine.errors import InvalidInputError


def test_blank_code_is_rejected() -> None:
    """A provider item must have a nonblank code."""
    with pytest.raises(InvalidInputError):
        ProviderItem("  ", "item", Decimal(1), "fund")


@pytest.mark.parametrize("field", ["code", "description", "amount"])
def test_invalid_field_identifies_path_and_feature(field: str) -> None:
    """Type validation identifies the rejected field and comparison feature."""
    values: dict[str, object] = {
        "code": "X",
        "description": "item",
        "amount": Decimal(1),
        "category": "fund",
    }
    values[field] = None
    with pytest.raises(InvalidInputError) as error:
        ProviderItem(**values)  # type: ignore[arg-type]
    assert error.value.field == f"ProviderItem.{field}"
    assert error.value.feature == "compare_totals"


def test_unknown_category_reports_context() -> None:
    """Unknown categories report their input path, feature and allowed choices."""
    with pytest.raises(InvalidInputError) as error:
        ProviderItem("X", "item", Decimal(1), "unknown")  # type: ignore[arg-type]
    assert error.value.field == "ProviderItem.category"
    assert error.value.feature == "compare_totals"
    assert str(error.value) == (
        "unknown category 'unknown'; one of "
        "['charge', 'fund', 'other', 'tfr_final_withholding', 'una_tantum']"
    )


def test_missing_total_reports_context() -> None:
    """An other item needs a total and reports the available totals."""
    with pytest.raises(InvalidInputError) as error:
        ProviderItem("X", "item", Decimal(1), "other")
    assert error.value.field == "ProviderItem.total"
    assert error.value.feature == "compare_totals"
    assert str(error.value) == (
        "the item needs a total among base_salary, gross, employee_contributions, "
        "employer_contributions, tax, net, tfr, employer_cost; got None"
    )
