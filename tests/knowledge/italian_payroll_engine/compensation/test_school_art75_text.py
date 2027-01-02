"""One-off allowance for eligible 2022-23 school service."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


@pytest.mark.parametrize(
    ("level", "category", "hours", "full", "award"),
    [
        ("DOCENTE_SECONDARIA", WorkerCategory.IMPIEGATO, 18, 18, "63.84"),
        ("COLLABORATORE_SCOLASTICO", WorkerCategory.OPERAIO, 36, 36, "44.11"),
        ("COLLABORATORE_SCOLASTICO", WorkerCategory.OPERAIO, 18, 36, "22.06"),
    ],
)
def test_2022_23_school_service_award(
    level: str, category: WorkerCategory, hours: int, full: int, award: str
) -> None:
    """CCNL 2019-21 art. 75 cc. 1-3, PDF p. 92: 63.84/44.11 as applicable.

    Half-time ATA: 44.11 x 18/36 rounds to 22.06. The historical service
    role certifies eligibility and requests the outstanding payment now.
    """
    result = commercio_run(
        ccnl_id="istruzione-ricerca-aran",
        level_code=level,
        category=category,
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(full)),
        roles=frozenset({"school_2022_23_service_eligible"}),
        employment_period=EmploymentPeriod(date(2022, 9, 1)),
    )
    assert [
        i.amount for i in result.pay_items if i.kind == "contract_renewal_arrears"
    ] == [Decimal(award)]
