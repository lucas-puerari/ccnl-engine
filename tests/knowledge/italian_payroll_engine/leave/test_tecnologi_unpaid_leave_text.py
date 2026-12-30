"""University unpaid leave adopted by the sequence art. 2, PDF p. 4.

2024 art. 103(2) PDF p. 122 grants unpaid leave for other work;
2008 art. 33(1) PDF p. 27 grants it for service abroad of a spouse.
Two approved days from the March 2026 entry tabellare (2025-2027
Table B2 PDF p. 22) cost 2 x 2,878.15 / 30 = EUR 191.88.
No pay item from university-area tables is due to the technologist.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-tecnologi-aran")


@pytest.mark.parametrize("reason", ["other_employment", "spouse_abroad"])
def test_two_days_of_approved_unpaid_leave(reason: str) -> None:
    """Two days deduct 191.88; (2,878.15 - 191.88) x .80 x .025 is 53.73.

    Period gross before posting the absence deduction is 2,824.42.
    """
    hired = date(2026, 2, 25)
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 2),
            Decimal(2),
            hourly_rate=Decimal("2878.15") / 30,
            end_date=date(2026, 3, 3),
            no_pay_due=True,
            suspends_accrual=True,
            reason=reason,
        ),
        ccnl_id="universita-tecnologi-aran",
        level_code="TECNOLOGO",
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    )
    assert result.period_gross == Decimal("2824.42")
    assert result.unpaid_absence_deduction == Decimal("191.88")
