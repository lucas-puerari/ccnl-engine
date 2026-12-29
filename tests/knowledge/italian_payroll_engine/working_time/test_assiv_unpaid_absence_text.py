"""2013 GPG arts. 113 (pp. 78-79) and 115 (p. 79): unpaid time."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


@pytest.mark.parametrize(
    ("days", "hours", "deduction"),
    [(1, "8", "56.50"), (None, "2", "16.98")],
    ids=["day", "hour"],
)
def test_an_unpaid_day_or_hour(days: int | None, hours: str, deduction: str) -> None:
    """Level 4: 1,468.88 / 26 = 56.50, and / 173 x 2 = 16.98."""
    day = date(2026, 4, 10)
    absence = AbsenceEvent(
        day,
        Decimal(hours),
        end_date=day,
        working_days=days,
        suspends_accrual=False,
        no_pay_due=False,
    )
    result = commercio_run(
        absence,
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert result.unpaid_absence_deduction == Decimal(deduction)
