"""Tests for the declared prior-year tax facts."""

from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts


@pytest.mark.parametrize(
    ("kwargs", "field"),
    [
        ({"unpaid_absence_days": -1}, "unpaid_absence_days"),
        ({"unpaid_absence_days": 367}, "unpaid_absence_days"),
        ({"unprotected_absence_months": -1}, "unprotected_absence_months"),
        ({"unprotected_absence_months": 13}, "unprotected_absence_months"),
        ({"arrears_unused_deductions": Decimal(-1)}, "arrears_unused_deductions"),
        ({"pay_above_ccnl": Decimal(-1)}, "pay_above_ccnl"),
        ({"employment_income": Decimal(-1)}, "employment_income"),
        ({"waived_regimes": frozenset({"invalid"})}, "waived_regimes['invalid']"),
        ({"waived_regimes": 1}, "waived_regimes"),
        ({"shortfall_deferral": 1}, "shortfall_deferral"),
        ({"foreign_taxes": [1]}, "foreign_taxes[0]"),
        ({"foreign_taxes": 1}, "foreign_taxes"),
        ({"special_supplement_requested": 1}, "special_supplement_requested"),
        ({"net_income_biennio": (Decimal(1),)}, "net_income_biennio"),
        ({"net_income_biennio": (Decimal(-1), Decimal(0))}, "net_income_biennio[0]"),
    ],
)
def test_invalid_facts_report_field_and_feature(
    kwargs: dict[str, Any], field: str
) -> None:
    """Invalid declarations identify the offending field and feature."""
    with pytest.raises(InvalidInputError) as exc:
        PriorYearTaxFacts(**kwargs)
    assert exc.value.field == f"PriorYearTaxFacts.{field}"
    assert exc.value.feature == "prior_year_tax_facts"


def test_zero_amounts_and_two_years_are_valid() -> None:
    """Zero is an allowed non-negative amount in each declared field."""
    facts = PriorYearTaxFacts(
        employment_income=Decimal(0),
        arrears_unused_deductions=Decimal(0),
        pay_above_ccnl=Decimal(0),
        unpaid_absence_days=0,
        net_income_biennio=(Decimal(0), Decimal(0)),
    )
    assert facts.net_income_biennio == (Decimal(0), Decimal(0))
    assert facts.employment_income == Decimal(0)


def test_maximum_absence_days_are_valid() -> None:
    """A leap year can have 366 unpaid absence days."""
    assert PriorYearTaxFacts(unpaid_absence_days=366).unpaid_absence_days == 366


@pytest.mark.parametrize("months", [0, 12])
def test_the_months_lost_go_from_none_to_the_year(months: int) -> None:
    """Zero is a known value, twelve a year without a month of work."""
    facts = PriorYearTaxFacts(unprotected_absence_months=months)
    assert facts.unprotected_absence_months == months
