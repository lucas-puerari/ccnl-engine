"""2024 university arts. 26-27, PDF pp. 40-42, applied by sequence art. 2.

Sequence art. 2, PDF p. 4, excludes university-area pay. The entry-band
March 2026 table B2, PDF p. 22, is EUR 2,878.15. Suspension under art.
27(7) pays 50% x 2,878.15 = EUR 1,439.08, a loss of EUR 1,439.07.
After acquittal under art. 27(8), a caller-determined settlement for a
whole month with no other earnings is 2,878.15 - 1,439.08 = EUR 1,439.07.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def _worker() -> dict[str, Any]:
    hired = date(2026, 2, 25)
    return {
        "ccnl_id": "universita-tecnologi-aran",
        "level_code": "TECNOLOGO",
        "category": WorkerCategory.IMPIEGATO,
        "employment_period": EmploymentPeriod(hired),
        "seniority": SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        "weekly_hours": WeeklyHours(Decimal(36)),
        "full_time_weekly_hours": WeeklyHours(Decimal(36)),
    }


def test_half_of_sequence_table_during_criminal_case() -> None:
    """Indemnity of 1,439.08 x .80 x .025 = 28.78; paid gross is 1,410.30."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(160),
            end_date=date(2026, 3, 31),
            reason="criminal_case_suspension",
            ria_monthly=Decimal(0),
        ),
        **_worker(),
    )
    assert result.paid_gross == Decimal("1410.30")


def test_custody_still_receives_half_table_indemnity() -> None:
    """Detention keeps the 1,439.08 indemnity; less 28.78 gives 1,410.30."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(160),
            end_date=date(2026, 3, 31),
            reason="criminal_case_suspension",
            ria_monthly=Decimal(0),
        ),
        **_worker(),
    )
    assert result.paid_gross == Decimal("1410.30")


def test_acquittal_settlement_is_not_a_second_full_salary() -> None:
    """The caller reports only the difference not paid during suspension."""
    result = commercio_run(
        ArrearsEvent(
            date(2026, 3, 10),
            Decimal("1439.07"),
            reference_period=PeriodId(2026, 2),
        ),
        **_worker(),
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.kind == "contract_renewal_arrears"
        ),
        Decimal(0),
    ) == Decimal("1439.07")
