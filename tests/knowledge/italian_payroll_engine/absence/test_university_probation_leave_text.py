"""University leave during public probation and on area promotion."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent, LeaveTakenEvent
from italian_payroll_engine.inputs import EmploymentPeriod, LeaveBalance, WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-aran")


def test_original_university_post_pays_nothing_during_new_probation() -> None:
    """Physical p. 113: EUR 1,949.99 + 182.26 is wholly deducted in March."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(156),
            end_date=date(2026, 3, 31),
            no_pay_due=True,
            suspends_accrual=True,
            reason="public_probation",
        ),
        ccnl_id="universita-aran",
        level_code="COLLABORATORE",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2024, 1, 1)),
    )
    assert result.unpaid_absence_deduction == Decimal("2132.25")
    assert result.paid_gross == Decimal(0)


def test_area_promotion_preserves_unused_paid_leave() -> None:
    """Art. 89(2), p. 108: eight unused days carry over; one taken leaves seven."""
    previous = LeaveBalance(LeaveBucket.FERIE, 2025, Decimal(96), Decimal(0))
    result = commercio_run(
        LeaveTakenEvent(date(2026, 3, 5), LeaveBucket.FERIE, Decimal(1)),
        ccnl_id="universita-aran",
        level_code="FUNZIONARIO",
        full_time_week_days=5,
        opening=fresh_tax_year(2026, leave_balances=(previous,)),
    )
    (retained,) = (
        balance
        for balance in result.leave_balances
        if balance.bucket == LeaveBucket.FERIE and balance.year == 2025
    )
    assert retained.residual == Decimal(7)
    assert result.unpaid_absence_deduction == Decimal(0)
