"""2024 art. 100(3), PDF p. 119: unrecovered leave reduces pay proportionally.

Sequence art. 2 PDF p. 4 grants the university legal leave rule but reserves
all economic treatment to the sequence. Its entry band from March 2026 is
EUR 2,878.15 per month (2025-2027 Table B2, PDF p. 22). Two unrecovered
hours at 2,878.15 / 156 cost EUR 36.90, not a university-area rate.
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


def test_two_unrecovered_hours_reduce_tabellare() -> None:
    """Two hours deduct 36.90; (2,878.15 - 36.90) x .80 x .025 is 56.83.

    Period gross before posting the absence deduction is 2,821.32.
    """
    hired = date(2026, 2, 25)
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 10),
            Decimal(2),
            hourly_rate=Decimal("2878.15") / 156,
            suspends_accrual=False,
            no_pay_due=False,
        ),
        ccnl_id="universita-tecnologi-aran",
        level_code="TECNOLOGO",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    )
    assert result.period_gross == Decimal("2821.32")
    assert result.unpaid_absence_deduction == Decimal("36.90")
