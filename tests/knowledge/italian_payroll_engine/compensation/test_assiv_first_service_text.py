"""2013 art. 68 p. 52: actual service, not formal paperwork, starts pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_a_guard_waiting_for_a_licence_starts_pay_on_first_service() -> None:
    """April 16-30 is 15 of 30 days: EUR 1,468.88 x 15/30 = 734.44.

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
