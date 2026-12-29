"""Signed 2022 PDF p. 70 art. 52: super grades are economic subdivisions.

Renewal PDF p. 37 prints the March 2026 ERN for levels 2, 2 super,
3 and 3 super. Their differences are EUR 39.15 and EUR 41.77 monthly.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("grade", "ern"),
    [("2", "1760.02"), ("2S", "1799.17"), ("3", "1853.17"), ("3S", "1894.94")],
)
def test_super_is_an_economic_subdivision(grade: str, ern: str) -> None:
    """The signed subdivision, not the underlying grade, sets the monthly ERN."""
    month = regular_period(ccnl_id="tessile-smi", level_code=grade, year=2026, month=3)
    earned = [
        item.amount for item in month.pay_items if item.kind == "base_salary_earning"
    ]
    assert earned == [Decimal(ern)]
