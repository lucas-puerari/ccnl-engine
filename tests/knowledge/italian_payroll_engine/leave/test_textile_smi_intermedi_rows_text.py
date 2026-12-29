"""SMI signed 2022 PDF p. 101, Art. 99: intermedi leave by tenure.

Four weeks on a five-day week are 20 days. Strictly after 12 years
there are 21, strictly after 20 years there are 25. At level 3 in
March 2026, EUR 1,853.17 minimum plus four EUR 7.75 biennial
increases is EUR 1,884.17. For a full month ending the employment,
21/12 x 8 x 1,884.17/173 = EUR 152.48; 25 days yield EUR 181.52.
"""

from dataclasses import replace
from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.leave.test_textile_smi_clerk_ferie_text import (  # noqa: E501
    _clerk,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("months", "days", "settlement"),
    [
        (144, "20", "145.22"),
        (145, "21", "152.48"),
        (240, "21", "152.48"),
        (241, "25", "181.52"),
    ],
)
def test_intermedio_entitlement(months: int, days: str, settlement: str) -> None:
    """The held intermedio duty selects Art. 99, not Art. 108 thresholds."""
    worker = replace(_clerk(months), roles=frozenset({"intermedio"}))
    result = regular_period(employment=worker, year=2026, month=3)
    assert (
        next(b.accrued for b in result.leave_balances if b.bucket.value == "ferie")
        == Decimal(days) / 12
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "leave_settlement_item"
    ] == [Decimal(settlement)]
