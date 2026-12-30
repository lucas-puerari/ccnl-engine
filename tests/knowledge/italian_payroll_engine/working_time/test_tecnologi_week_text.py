"""Sequence 24 February 2026 art. 3(1), PDF p. 5: 36h/week.

The 2025-2027 Table B2 PDF p. 22 sets EUR 2,878.15 per month from
March 2026 in the entry band. A declared 18h week is 18/36 of
full time: 2,878.15 / 2 = EUR 1,439.08, rounded at the cent.
Five and six working days both total 36 hours, but this test does not
pretend to implement the separate day-credit / quadrimester rules.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def test_normal_week_proportions_entry_salary() -> None:
    """The caller states the 36-hour reference week for part-time pay."""
    hired = date(2026, 2, 25)
    worker: dict[str, Any] = {
        "ccnl_id": "universita-tecnologi-aran",
        "level_code": "TECNOLOGO",
        "employment_period": EmploymentPeriod(hired),
        "seniority": SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    }
    full = commercio_run(**worker)
    half = commercio_run(
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
        **worker,
    )
    assert gross_before_public_tfr(full) == Decimal("2878.15")
    assert gross_before_public_tfr(half) == Decimal("1439.08")
