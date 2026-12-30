"""2024 art. 102(2), PDF p. 122: six parental hours equal one leave day.

Sequence Table B2 sets the 2026 technologist monthly pay at EUR 2,878.15.
One day costs 2,878.15 / 30 = EUR 95.94, not six hourly-divisor
quotas. The first 30 parental days retain whole pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveTaken
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import HourlyParentalLeaveEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def test_six_hours_deduct_one_daily_quota() -> None:
    """The conventional leave day uses monthly pay divided by 30."""
    ccnl = load_ccnl("universita-tecnologi-aran")
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.parental_hourly is not None
    assert ccnl.work_rules.parental_hourly.daily_quota_hours
    result = commercio_run(
        HourlyParentalLeaveEvent(
            (LeaveHours(date(2026, 3, 2), Decimal(6)),),
            date(2025, 6, 1),
            ParentalLeaveTaken(0, 0, 0),
            Decimal(6),
            topped_up_days_before=Decimal(0),
            local_hourly_agreement=False,
        ),
        ccnl_id="universita-tecnologi-aran",
        level_code="TECNOLOGO",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 2, 25)),
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "absence_deduction"
    ] == [Decimal("95.94")]
    assert [
        item.amount
        for item in result.pay_items
        if item.kind == "absence_integration_item"
    ] == [Decimal("95.94")]
    assert gross_before_public_tfr(result) - result.unpaid_absence_deduction == Decimal(
        "2878.15"
    )
