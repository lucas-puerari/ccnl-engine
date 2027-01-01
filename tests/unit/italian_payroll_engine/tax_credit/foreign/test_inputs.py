"""Foreign tax paid, one entry per State (art. 165 c. 3 TUIR)."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.irpef.declaration.inputs import (
    ForeignTaxPaid,
    PriorYearTaxFacts,
)
from italian_payroll_engine.tax_credit.foreign.inputs import EarlierYearTax


def _paid(
    country: str = "FR", income: str = "1000", tax: str = "100"
) -> ForeignTaxPaid:
    return ForeignTaxPaid(country, Decimal(income), Decimal(tax))


@pytest.mark.parametrize("country", ["IT", "fr", "FRA", "", 33])
def test_country_is_a_foreign_iso_code(country: object) -> None:
    """An ISO 3166-1 alpha-2 code of a State other than Italy."""
    with pytest.raises(InvalidInputError, match="country") as exc:
        ForeignTaxPaid(country, Decimal(1), Decimal(0))  # type: ignore[arg-type]
    assert exc.value.field == "ForeignTaxPaid.country"
    assert exc.value.feature == "foreign_tax_credit"


@pytest.mark.parametrize(
    ("income", "tax", "field"),
    [
        (Decimal(0), Decimal(0), "income"),
        (Decimal(-1), Decimal(0), "income"),
        (Decimal(1), Decimal(-1), "tax"),
        (Decimal(1), Decimal("NaN"), "tax"),
        (1, Decimal(0), "income"),
    ],
)
def test_amounts_are_in_range(income: object, tax: object, field: str) -> None:
    """Positive income, non-negative tax, both finite Decimals."""
    with pytest.raises(InvalidInputError, match=field) as exc:
        ForeignTaxPaid("FR", income, tax)  # type: ignore[arg-type]
    assert exc.value.field == f"ForeignTaxPaid.{field}"
    assert exc.value.feature == "foreign_tax_credit"


def test_zero_tax_is_accepted() -> None:
    """Income taxed abroad at zero gives no credit but is valid."""
    assert _paid(tax="0").tax == Decimal(0)


def test_facts_store_a_list_as_a_tuple() -> None:
    """A list of entries is accepted and stored as a tuple."""
    facts = PriorYearTaxFacts(foreign_taxes=[_paid(), _paid("DE")])  # type: ignore[arg-type]
    assert facts.foreign_taxes == (_paid(), _paid("DE"))


def test_facts_reject_two_entries_of_one_state() -> None:
    """The credit is per State: the entries of one State are summed first."""
    with pytest.raises(InvalidInputError, match="same State") as exc:
        PriorYearTaxFacts(foreign_taxes=(_paid(), _paid(tax="5")))
    assert exc.value.field == "PriorYearTaxFacts.foreign_taxes"
    assert exc.value.feature == "foreign_tax_credit"


def test_facts_reject_an_entry_of_another_type() -> None:
    """Each entry is a ForeignTaxPaid."""
    with pytest.raises(InvalidInputError, match="ForeignTaxPaid"):
        PriorYearTaxFacts(foreign_taxes=(("FR", 1, 1),))  # type: ignore[arg-type]


def test_facts_reject_a_value_that_is_not_a_sequence() -> None:
    """The entries come as a tuple or a list."""
    with pytest.raises(InvalidInputError, match="foreign_taxes"):
        PriorYearTaxFacts(foreign_taxes=_paid())  # type: ignore[arg-type]


def test_one_state_twice_for_two_years() -> None:
    """A State of this year and of an earlier year are two entries."""
    earlier = EarlierYearTax(2025, Decimal(1), Decimal(1), Decimal(1), Decimal(0))
    facts = PriorYearTaxFacts(
        foreign_taxes=(
            ForeignTaxPaid("FR", Decimal(1), Decimal(0)),
            ForeignTaxPaid("FR", Decimal(1), Decimal(0), earlier=earlier),
        )
    )
    assert len(facts.foreign_taxes) == 2


@pytest.mark.parametrize(
    "field", ["gross_tax", "net_tax", "taxable_income", "credit_used"]
)
def test_earlier_year_amounts_are_not_negative(field: str) -> None:
    """The CU amounts of the earlier year are non-negative."""
    values = {
        "gross_tax": Decimal(1),
        "net_tax": Decimal(1),
        "taxable_income": Decimal(1),
        "credit_used": Decimal(0),
    }
    values[field] = Decimal(-1)
    with pytest.raises(InvalidInputError) as exc:
        EarlierYearTax(2025, **values)
    assert exc.value.field == f"EarlierYearTax.{field}"
    assert exc.value.feature == "foreign_tax_credit"


def test_earlier_is_an_earlier_year_tax() -> None:
    """Another type for earlier is rejected."""
    with pytest.raises(InvalidInputError) as exc:
        ForeignTaxPaid("FR", Decimal(1), Decimal(0), earlier=2025)  # type: ignore[arg-type]
    assert exc.value.field == "ForeignTaxPaid.earlier"
    assert exc.value.feature == "foreign_tax_credit"


@pytest.mark.parametrize(("year", "valid"), [(1973, False), (1974, True)])
def test_earlier_year_lower_bound(year: int, valid: bool) -> None:
    """The first accepted earlier tax year is 1974."""
    if valid:
        assert (
            EarlierYearTax(year, Decimal(0), Decimal(0), Decimal(0), Decimal(0)).year
            == year
        )
    else:
        with pytest.raises(InvalidInputError) as exc:
            EarlierYearTax(year, Decimal(0), Decimal(0), Decimal(0), Decimal(0))
        assert exc.value.field == "EarlierYearTax.year"
        assert exc.value.feature == "foreign_tax_credit"
