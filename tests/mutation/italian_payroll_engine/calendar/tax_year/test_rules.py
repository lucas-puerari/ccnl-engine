"""The rule that attributes a run to its tax year, TUIR art. 51 c. 1."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.calendar.tax_year.rules import (
    TaxYearAttribution,
    TaxYearBasis,
    TaxYearPolicy,
)


@pytest.mark.parametrize(
    ("payment", "year", "basis"),
    [
        (date(2026, 12, 28), 2026, TaxYearBasis.CASH),
        (date(2027, 1, 12), 2026, TaxYearBasis.EXTENDED_CASH),
        (date(2027, 1, 13), 2027, TaxYearBasis.CASH),
    ],
    ids=["in-the-year", "by-12-january", "after-12-january"],
)
def test_december_2026_and_the_rule_of_its_year(
    payment: date, year: int, basis: TaxYearBasis
) -> None:
    """The attribution says which of cash and extended cash chose the year."""
    attribution = TaxYearPolicy().attribute(date(2026, 12, 1), payment)
    assert attribution == TaxYearAttribution(year, basis)
