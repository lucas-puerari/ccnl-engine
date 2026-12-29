"""School leave accrual, signed 2007 agreement, Arts. 13 and 39."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours, WorkPattern
from italian_payroll_engine.period.results import PeriodResult
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")
_ID = "istruzione-ricerca-aran"
_LEVEL = "COLLABORATORE_SCOLASTICO"


def _run(
    *,
    level_code: str = _LEVEL,
    employment_period: EmploymentPeriod | None = None,
    full_time_week_days: int | None = None,
    weekly_hours: WeeklyHours | None = None,
    full_time_weekly_hours: WeeklyHours | None = None,
    work_pattern: WorkPattern | None = None,
) -> PeriodResult:
    return commercio_run(
        ccnl_id=_ID,
        level_code=level_code,
        employment_period=employment_period or EmploymentPeriod(date(2018, 1, 1)),
        full_time_week_days=full_time_week_days,
        weekly_hours=weekly_hours,
        full_time_weekly_hours=full_time_weekly_hours,
        work_pattern=work_pattern,
    )


def _earned(result: PeriodResult) -> Decimal:
    return next(b.accrued for b in result.leave_balances if b.bucket.value == "ferie")


def test_annual_leave_tiers_and_service_month() -> None:
    """Art. 13 cc. 2-4, 6, pp. 23-24: 30/12 = 2.5; 32/12 = 8/3 days."""
    new = _run(employment_period=EmploymentPeriod(date(2026, 3, 1)))
    established = _run(employment_period=EmploymentPeriod(date(2018, 1, 1)))
    short = _run(employment_period=EmploymentPeriod(date(2026, 3, 17)))
    assert _earned(new) == Decimal(30) / 12
    assert _earned(established) == Decimal(32) / 12
    assert _earned(short) == 0


def test_vertical_teacher_week_prorates_leave_not_just_wages() -> None:
    """Art. 39 c. 11 p. 44: 32/12 x 3/6 = 4/3 working days."""
    result = _run(
        level_code="DOCENTE_SECONDARIA",
        full_time_week_days=6,
        weekly_hours=WeeklyHours(Decimal(9)),
        full_time_weekly_hours=WeeklyHours(Decimal(18)),
        work_pattern=WorkPattern(
            weekday_hours=(
                Decimal(3),
                Decimal(3),
                Decimal(3),
                Decimal(0),
                Decimal(0),
                Decimal(0),
                Decimal(0),
            )
        ),
    )
    assert _earned(result) == Decimal(32) * 3 / 6 / 12
