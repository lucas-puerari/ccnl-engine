"""AFAM 2010 Art. 5(1), p. 5: approved leave without pay for one year."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("afam-aran")


@pytest.mark.parametrize(
    "reason",
    ["other_public_employment", "public_probation", "technical_staff_new_probation"],
)
def test_approved_public_employment_leave_stops_ordinary_pay(reason: str) -> None:
    """One whole month of the approved leave pays neither base salary nor CIA.

    EUR 1,698.52 tabellare + EUR 126.98 CIA = EUR 1,825.50. Withhold
    that amount for March; the originating employment pays EUR 0. This
    also applies during a new formal probation after winning a competition
    under January 2024 Art. 167(9), pp. 198-199.
    """
    leave = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(160),
        end_date=date(2026, 3, 31),
        no_pay_due=True,
        suspends_accrual=True,
        reason=reason,
    )
    result = commercio_run(
        leave,
        ccnl_id="afam-aran",
        level_code="ASSISTENTE",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert result.period_gross == Decimal("1825.50")
    assert result.unpaid_absence_deduction == Decimal("1825.50")
    assert result.paid_gross == Decimal(0)
