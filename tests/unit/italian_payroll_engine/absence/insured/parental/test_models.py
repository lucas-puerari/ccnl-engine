"""Parental indemnity income threshold."""

from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.parental.models import ParentalRates
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)


@pytest.mark.parametrize(
    ("income", "year", "expected"),
    [
        (Decimal(2499), 2025, Decimal("0.30")),
        (Decimal(2500), 2025, Decimal(0)),
        (Decimal(2501), 2025, Decimal(0)),
        (None, 2025, None),
        (Decimal(1), 2024, None),
    ],
)
def test_beyond_rate_requires_income_below_yearly_threshold(
    income: Decimal | None, year: int, expected: Decimal | None
) -> None:
    """The threshold is 2.5 times the year's minimum, here 2,500."""
    rates = ParentalRates(
        indemnity_rate=Decimal("0.30"),
        enhanced_rate=Decimal("0.80"),
        daily_divisor=30,
        month_days=30,
        own_months=3,
        shared_months=3,
        single_parent_months=9,
        child_age_years=14,
        enhanced_age_years=6,
        enhanced=(),
        income_multiple=Decimal("2.5"),
        minimum_pension_yearly={2025: Decimal(1000)},
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )
    assert rates.beyond_rate(income, year) == expected
