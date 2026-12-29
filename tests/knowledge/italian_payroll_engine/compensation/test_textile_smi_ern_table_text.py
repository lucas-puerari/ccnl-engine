"""SMI renewal PDF p. 37: the ten printed ERN grades for 2026 and 2027.

The 2026 first grade is EUR 1,469.68 and the 2027 last grade is
EUR 2,518.68. These amounts come from the signed table, not a payroll result.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("grade", "amount_2026", "amount_2027"),
    [
        ("1", "1469.68", "1560.00"),
        ("2", "1760.02", "1803.70"),
        ("2S", "1799.17", "1843.81"),
        ("3", "1853.17", "1899.25"),
        ("3S", "1894.94", "1941.98"),
        ("4", "1938.95", "1986.95"),
        ("5", "2037.96", "2088.36"),
        ("6", "2175.37", "2229.13"),
        ("7", "2318.50", "2376.10"),
        ("8", "2457.72", "2518.68"),
    ],
)
def test_the_signed_ern_table(grade: str, amount_2026: str, amount_2027: str) -> None:
    """The active base salary of every grade agrees with both printed columns."""
    for year, amount in ((2026, amount_2026), (2027, amount_2027)):
        result = regular_period(
            ccnl_id="tessile-smi", level_code=grade, year=year, month=3
        )
        earned = [i.amount for i in result.pay_items if i.kind == "base_salary_earning"]
        assert earned == [Decimal(amount)]
