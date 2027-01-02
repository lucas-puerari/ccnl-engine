"""CurrentYearTaxFacts: the income of the tax year beyond this employment."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.spell.models import EmploymentSpell
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.irpef.other_income.inputs import (
    CurrentYearTaxFacts,
    IncomeEstimateQuality,
)
from italian_payroll_engine.irpef.prior.inputs import PriorEmployerIncome

_DAY = date(2026, 3, 1)


def _facts(**overrides: object) -> CurrentYearTaxFacts:
    fields: dict[str, object] = {
        "tax_year": 2026,
        "other_employment_income": Decimal(5000),
        "other_employment_inps_base": Decimal(5500),
        "other_income": Decimal(1500),
        "main_dwelling_income": Decimal(500),
        "exempt_regime_income": Decimal(800),
        "estimated_on": _DAY,
        "quality": IncomeEstimateQuality.DECLARED,
    }
    fields.update(overrides)
    return CurrentYearTaxFacts(**fields)  # type: ignore[arg-type]


def test_external_income_excludes_the_main_dwelling() -> None:
    """5,000 + 1,500 - 500 (art. 12 c. 4-bis)."""
    assert _facts().external_income == Decimal(6000)


def test_somma_esente_income_adds_the_exempt_regimes() -> None:
    """6,000 + 800 exempt under the impatriati regime (L. 207/2024 c. 9)."""
    assert _facts().somma_esente_income == Decimal(6800)


def test_employment_only_states_zero_other_income() -> None:
    """Declaring no other income is an explicit fact, not a default."""
    facts = CurrentYearTaxFacts.employment_only(2026, _DAY)
    assert facts.external_income == Decimal(0)
    assert facts.somma_esente_income == Decimal(0)
    assert facts.other_employment_inps_base == Decimal(0)
    assert facts.quality is IncomeEstimateQuality.DECLARED
    assert facts.tax_year == 2026


def test_quality_string_is_normalized() -> None:
    """The string value of a quality is accepted."""
    assert _facts(quality="estimated").quality is IncomeEstimateQuality.ESTIMATED


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("other_employment_income", Decimal(-1)),
        ("other_employment_inps_base", Decimal(-1)),
        ("other_employment_inps_base", None),
        ("other_income", Decimal("-0.01")),
        ("main_dwelling_income", Decimal(-1)),
        ("exempt_regime_income", Decimal(-1)),
        ("other_income", None),
        ("estimated_on", None),
        ("tax_year", 26),
        ("tax_year", 10000),
        ("quality", "guessed"),
        ("prior_employers", None),
        ("art15_expenses", None),
        ("prior_employers", (None,)),
        ("art15_expenses", (None,)),
    ],
)
def test_invalid_field_raises(field: str, value: object) -> None:
    """Every amount is required and non-negative; the year has four digits."""
    with pytest.raises(InvalidInputError) as caught:
        _facts(**{field: value})
    suffix = "[0]" if value == (None,) else ""
    assert caught.value.field == f"CurrentYearTaxFacts.{field}{suffix}"
    assert caught.value.feature == "current_year_tax_facts"


@pytest.mark.parametrize("year", [1970, 9999])
def test_tax_year_includes_boundary_years(year: int) -> None:
    """The accepted year range includes both endpoints."""
    assert _facts(tax_year=year).tax_year == year


def test_prior_employer_taxable_cannot_exceed_other_employment_income() -> None:
    """Certified income included in the other income cannot exceed its total."""
    prior = PriorEmployerIncome(
        spell=EmploymentSpell(_DAY, _DAY, False),
        taxable=Decimal("5000.01"),
        irpef_withheld=Decimal(0),
        trattamento_paid=Decimal(0),
        regional_surtax_withheld=Decimal(0),
        municipal_advance_withheld=Decimal(0),
        municipal_surtax_withheld=Decimal(0),
        somma_esente_paid=Decimal(0),
    )
    with pytest.raises(InvalidInputError) as caught:
        _facts(prior_employers=(prior,))
    assert caught.value.field == "CurrentYearTaxFacts.prior_employers"
    assert caught.value.feature == "current_year_tax_facts"
    assert str(caught.value) == (
        "prior_employers certify 5000.01 of taxable income, more than "
        "other_employment_income (5000), which holds it"
    )


def test_main_dwelling_above_other_income_raises() -> None:
    """The excluded main dwelling income is part of the other income."""
    with pytest.raises(InvalidInputError) as caught:
        _facts(other_income=Decimal(100), main_dwelling_income=Decimal("100.01"))
    assert caught.value.field == "CurrentYearTaxFacts.main_dwelling_income"
    assert caught.value.feature == "current_year_tax_facts"
    assert str(caught.value) == (
        "main_dwelling_income 100.01 is excluded from other_income "
        "and cannot exceed it (100)"
    )
