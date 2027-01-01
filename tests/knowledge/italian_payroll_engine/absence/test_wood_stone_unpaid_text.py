"""2014 signed CCNL art. 72 PDF p. 65; hourly divisor art. 42 p. 37.

On wood D's January 2026 EUR 1,639.71 tabular pay, one unpaid hour
costs 1,639.71 / 174 = EUR 9.42. DECLARED READING: one whole working day
costs 1,639.71 / 26 = EUR 63.07, the smaller worker-favourable deduction
where the contract does not state a daily divisor.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodResult
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def _run(hours: str, days: int | None) -> PeriodResult:
    """Deduct the caller's unpaid absence in wood D.

    Returns:
        The January payslip with its absence deduction.
    """
    return commercio_run(
        AbsenceEvent(
            date(2026, 1, 15),
            Decimal(hours),
            working_days=days,
            no_pay_due=True,
        ),
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )


def test_unpaid_hour_uses_174_hourly_divisor() -> None:
    """Art. 42: EUR 1,639.71 / 174 rounds to EUR 9.42 for one hour."""
    assert _run("1", None).unpaid_absence_deduction == Decimal("9.42")


def test_half_hour_and_eight_separately_reported_hours() -> None:
    """Art. 42 p. 37: 1,639.71 / 174 for the stated hourly absence.

    Eight hourly absences without a stated full day use the hourly rate,
    unlike one explicitly reported whole day under the declared /26 rule.
    They are also the recovery of art. 29 p. 32: 24 accumulated overtime
    hours yield eight unpaid rest hours in the following semester, stated
    by the employer as the same hourly absence.
    """
    assert _run("0.5", None).unpaid_absence_deduction == Decimal("4.71")
    assert _run("8", None).unpaid_absence_deduction == Decimal("75.39")


def test_unpaid_day_uses_worker_favourable_daily_divisor() -> None:
    """Art. 72: one unpaid day; declared daily quota EUR 1,639.71 / 26."""
    assert _run("8", 1).unpaid_absence_deduction == Decimal("63.07")
