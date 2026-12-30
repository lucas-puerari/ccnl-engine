"""2024 art. 26(2), PDF p. 40: precautionary days counted as unpaid sanction.

The university states the two sanction days in the sanction month. At the
2026 sequence Table B2 rate, 2 x EUR 2,878.15 / 30 = EUR 191.88 withheld;
EUR 2,878.15 - EUR 191.88 = EUR 2,686.27 remains.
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
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def test_two_converted_days_withheld_in_sanction_month() -> None:
    """Two sanction days leave 2,878.15 - 191.88 = 2,686.27 common pay.

    The reduction is 2,686.27 x .80 x .025 = 53.73; paid gross is 2,632.54.
    """
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 2),
            Decimal(2),
            hourly_rate=Decimal("2878.15") / 30,
            end_date=date(2026, 3, 3),
            no_pay_due=True,
            suspends_accrual=True,
            reason="disciplinary_suspension",
        ),
        ccnl_id="universita-tecnologi-aran",
        level_code="TECNOLOGO",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 2, 25)),
        seniority=SeniorityFact.since(
            date(2026, 2, 25), SenioritySource.EMPLOYER_RECORDS
        ),
    )
    assert result.unpaid_absence_deduction == Decimal("191.88")
    assert result.period_gross - result.unpaid_absence_deduction == Decimal("2632.54")
