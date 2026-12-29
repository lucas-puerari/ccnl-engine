"""2013 art. 120, PDF p. 82: employer may suspend unpaid on licence loss."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_a_month_of_employer_elected_licence_suspension_is_unpaid() -> None:
    """Level 4, April 2026: 26/26 of EUR 1,468.88 is withheld."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 4, 1),
            Decimal(176),
            end_date=date(2026, 4, 30),
            working_days=26,
            no_pay_due=True,
            reason="licence_loss_suspension",
        ),
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        month=4,
    )
    assert result.period_gross == Decimal("1468.88")
    assert result.unpaid_absence_deduction == Decimal("1468.88")
