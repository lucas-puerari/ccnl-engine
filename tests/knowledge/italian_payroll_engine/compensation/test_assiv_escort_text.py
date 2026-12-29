"""2013 art. 31 table B, PDF p. 40: head escort earns EUR 0.50 per hour."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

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


def test_escort_hours_do_not_increase_tfr() -> None:
    """Art. 31 p. 40 excludes the EUR 4.00 from the TFR base."""
    common = {
        "ccnl_id": "vigilanza-privata-assiv",
        "level_code": "4",
        "category": WorkerCategory.OPERAIO,
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
        "month": 4,
    }
    with_hours = commercio_run(
        assigned_tasks={"escort_lead_hours": Decimal(8)},
        **common,  # type: ignore[arg-type]
    )
    without = commercio_run(**common)  # type: ignore[arg-type]
    assert tfr_quota(with_hours) == tfr_quota(without)
