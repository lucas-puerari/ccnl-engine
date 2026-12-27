"""2013 art. 31 table B, PDF p. 40: head escort earns EUR 0.50 per hour."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_eight_head_escort_hours_pay_four_euros() -> None:
    """Eight actual hours pay 8 x EUR 0.50 = EUR 4, not a daily quota."""
    result = commercio_run(
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        month=4,
        assigned_tasks={"escort_lead_hours": Decimal(8)},
    )
    assert result.period_gross == Decimal("1472.88")
    assert any(
        item.item_id.startswith("allowance_escort_lead_hours")
        and item.amount == Decimal("4.00")
        for item in result.pay_items
    )
