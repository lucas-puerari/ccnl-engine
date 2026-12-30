"""2013 art. 68 p. 52: actual service, not formal paperwork, starts pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_a_guard_waiting_for_a_licence_starts_pay_on_first_service() -> None:
    """April 16-30 has 13 of the 26 payable days: EUR 1,468.88 / 2 = 734.44.

    Formal paperwork dated April 1 does not confer pay or seniority before
    the guard can actually work; the caller sets employment_period.started_on
    to April 16, not the formal document's date.
    """
    result = commercio_run(
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 4, 16)),
    )
    assert result.period_gross == Decimal("734.44")


def test_a_month_worked_in_part_loses_a_quota_for_each_day_missed() -> None:
    """Art. 113 p. 79: 2 February 2026, a Monday, misses no payable day.

    February has 24 payable days: 24 quotas of 26 would pay EUR 1,309.74 to a
    guard who worked them all, while the article deducts the days not worked.
    """
    result = commercio_run(
        month=2,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 2, 2)),
    )
    assert result.period_gross == Decimal("1418.88")
