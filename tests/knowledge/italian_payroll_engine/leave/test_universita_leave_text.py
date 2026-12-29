"""University leave: signed 2024 arts. 95, 109, pp. 111-112, 131.

Six-day full-time leave is 32 days (30 until three years); five-day
leave is 28 (26 until three years). A served month earns one twelfth;
exactly fifteen days do not count. A three-day vertical week earns 3/5
of the five-day entitlement. The 2008 art. 22(2)(a), p. 19 also gives
fixed-term staff leave proportional to the service actually rendered.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
    WorkPattern,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.results import PeriodResult
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

pytestmark = pytest.mark.census("universita-aran")


def _run(
    hired: date,
    *,
    week: int = 5,
    pattern: WorkPattern | None = None,
    fixed: bool = False,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="universita-aran",
                level_code="COLLABORATORE",
                category=WorkerCategory.IMPIEGATO,
                contract_type=FixedTerm() if fixed else Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                full_time_week_days=week,
                work_pattern=pattern,
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=()),
        )
    )


def _earned(result: PeriodResult) -> Decimal:
    return result.closing_state.accrual.leave.balance(LeaveBucket.FERIE, 2026).accrued


@pytest.mark.parametrize(
    ("hired", "week", "days"),
    [
        (date(2020, 1, 1), 6, 32),
        (date(2026, 1, 1), 6, 30),
        (date(2020, 1, 1), 5, 28),
        (date(2026, 1, 1), 5, 26),
    ],
)
def test_full_time_and_new_hire_monthly_leave(
    hired: date, week: int, days: int
) -> None:
    """Art. 95 cc. 2-5, 7: one month is 32/12, 30/12, 28/12 or 26/12."""
    result = _run(hired, week=week)
    assert _earned(result) == Decimal(days) / 12
    assert (
        result.closing_state.accrual.leave.balance(
            LeaveBucket.EX_FESTIVITA, 2026
        ).accrued
        == (Decimal(24) if week == 6 else Decimal("28.8")) / 12
    )


def test_fixed_term_leave_counts_only_months_worked() -> None:
    """2008 art. 22(2)(a), p. 19; 2024 art. 95(7), p. 111.

    March 16-31 is sixteen days, hence 26/12 days; March 17-31 is
    fifteen days, hence no month and no accrued days.
    """
    first = _run(date(2026, 3, 16), fixed=True)
    second = _run(date(2026, 3, 17), fixed=True)
    assert _earned(first) == Decimal(26) / 12
    assert _earned(second) == 0
    # Art. 95(6): four further rest days, 4 * (36 / 5) = 28.8 hours/year.
    assert (
        first.closing_state.accrual.leave.balance(
            LeaveBucket.EX_FESTIVITA, 2026
        ).accrued
        == Decimal("28.8") / 12
    )
    assert (
        second.closing_state.accrual.leave.balance(
            LeaveBucket.EX_FESTIVITA, 2026
        ).accrued
        == 0
    )


def test_vertical_part_time_scales_days_not_daily_hours() -> None:
    """2008 art. 21(10), p. 18; 2024 art. 109(9), p. 131.

    Three of five working days give 28 * 3 / 5 / 12 = 1.4 days in March.
    """
    pattern = WorkPattern(
        weekday_hours=(
            Decimal(8),
            Decimal(8),
            Decimal(8),
            Decimal(0),
            Decimal(0),
            Decimal(0),
            Decimal(0),
        )
    )
    assert _earned(_run(date(2020, 1, 1), pattern=pattern)) == Decimal("1.4")
