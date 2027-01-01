"""The rule that attributes a run to its tax year, TUIR art. 51 c. 1."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.calendar.tax_year.rules import (
    TaxYearAttribution,
    TaxYearBasis,
    TaxYearPolicy,
    monthly_payment_date,
)
from italian_payroll_engine.errors import InvalidInputError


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


def test_a_payment_before_its_period_is_refused_as_a_tax_year_input() -> None:
    """30 November cannot pay December: the period starts on 1 December."""
    with pytest.raises(InvalidInputError) as raised:
        TaxYearPolicy().attribute(date(2026, 12, 1), date(2026, 11, 30))

    assert raised.value.feature == "tax_year"


@pytest.mark.parametrize("day", [1, 28])
def test_a_run_is_paid_on_the_stated_day_of_its_month(day: int) -> None:
    """The first and the 28th, which every month has, are both accepted."""
    assert monthly_payment_date(2026, 2, day) == date(2026, 2, day)


@pytest.mark.parametrize("day", [0, 29])
def test_a_day_not_every_month_has_is_refused_as_a_payment_date(day: int) -> None:
    """Only 1 to 28 are days of every month."""
    with pytest.raises(InvalidInputError) as raised:
        monthly_payment_date(2026, 2, day)

    assert raised.value.feature == "payment_date"
