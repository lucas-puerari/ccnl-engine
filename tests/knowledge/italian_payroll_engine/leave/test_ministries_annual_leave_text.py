"""Funzioni Centrali annual leave and recovery days on the stated work week."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
    TerminationCause,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("funzioni-centrali-aran")
_CCNL = "funzioni-centrali-aran"
_LEVEL = "ASSISTENTI"
_PERIOD = EmploymentPeriod(date(2020, 1, 1))


def _run(
    year: int,
    month: int,
    *,
    period: EmploymentPeriod = _PERIOD,
    seniority: SeniorityFact | None = None,
    week: int = 5,
    pattern: WorkPattern | None = None,
    contract: FixedTerm | None = None,
) -> PeriodResult:
    """Run the specified month for the same public pay grade.

    Returns:
        The result with pay and leave accrual.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code=_LEVEL,
                contract_type=contract or Permanent(),
                employment_period=period,
                seniority=seniority
                or SeniorityFact.since(
                    period.started_on, SenioritySource.EMPLOYER_RECORDS
                ),
                weekly_hours=WeeklyHours(Decimal(36 if pattern is None else "21.6")),
                full_time_weekly_hours=WeeklyHours(Decimal(36)),
                full_time_week_days=week,
                work_pattern=pattern,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(),
        )
    )


@pytest.mark.parametrize(
    ("year", "week", "new", "annual", "recovery"),
    [
        pytest.param(2026, 5, False, 28, "28.8", id="five"),
        pytest.param(2026, 6, False, 32, "24", id="six"),
        pytest.param(2026, 5, True, 26, "28.8", id="five-first-public-hire"),
        pytest.param(2026, 6, True, 30, "24", id="six-first-public-hire"),
        pytest.param(2027, 5, True, 28, "28.8", id="five-2027"),
        pytest.param(2027, 6, True, 32, "24", id="six-2027"),
    ],
)
def test_annual_entitlements_on_five_and_six_days(
    year: int, week: int, new: bool, annual: int, recovery: str
) -> None:
    """c209278 art. 21 pp. 32-33 through 2026; c246097 art. 21 pp. 29-31 from 2027.

    Each March credits days/12; recovery four times 36/5 = 28.8 h/year,
    or four times 36/6 = 24 h/year. Earlier public service counts.
    """
    result = _run(
        year,
        3,
        period=EmploymentPeriod(date(year, 3, 1)),
        seniority=SeniorityFact.since(
            date(year if new else 2020, 3, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        week=week,
    )
    balances = {b.bucket: b.accrued for b in result.leave_balances}
    assert balances[LeaveBucket.FERIE] == Decimal(annual) / 12
    assert balances[LeaveBucket.EX_FESTIVITA] == Decimal(recovery) / 12


@pytest.mark.parametrize(
    ("days", "hours_per_day", "annual"),
    [
        pytest.param(5, "4.32", "28", id="horizontal"),
        pytest.param(3, "7.2", "16.8", id="vertical"),
    ],
)
def test_part_time_leave_uses_scheduled_days_not_pay_share(
    days: int, hours_per_day: str, annual: str
) -> None:
    """c246097 art. 29(9-10) p. 42: both earn 60% pay but 28 or 28 x 3/5 days."""
    result = _run(
        2026,
        9,
        pattern=WorkPattern(
            weekday_hours=(Decimal(hours_per_day),) * days + (Decimal(0),) * (7 - days)
        ),
    )
    leave = next(b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE)
    assert leave.accrued == Decimal(annual) / 12
    assert sum(
        i.amount for i in result.pay_items if i.item_id.startswith("base_salary_")
    ) == Decimal("1100.74")


@pytest.mark.parametrize(
    ("eligible", "amount"),
    [
        pytest.param(False, "0", id="refused"),
        pytest.param(True, "145.72", id="certified"),
    ],
)
def test_unused_leave_cashout_requires_involuntary_inability(
    eligible: bool, amount: str
) -> None:
    """c246097 art. 21(12) p. 30: March 2027 pays 28/12 x 1873.56/30 = 145.72."""
    result = _run(
        2027,
        3,
        period=EmploymentPeriod(
            date(2027, 3, 1),
            date(2027, 3, 31),
            ended_by=TerminationCause.RESIGNATION,
            leave_cashout_eligible=eligible,
        ),
    )
    assert sum(
        i.amount for i in result.pay_items if i.item_id.startswith("leave_ferie_")
    ) == Decimal(amount)


@pytest.mark.parametrize(
    ("year", "hired", "days"),
    [
        pytest.param(2026, date(2020, 1, 1), "22.4", id="ordinary"),
        pytest.param(2026, date(2025, 6, 1), "20.8", id="first-hire"),
        pytest.param(2027, date(2026, 6, 1), "22.4", id="first-hire-2027"),
    ],
)
def test_four_day_week_scales_the_leave(year: int, hired: date, days: str) -> None:
    """c209278 art. 18(3), p. 30: 28 x 4/5 = 22.4 and 26 x 4/5 = 20.8 days."""
    result = _run(year, 1, period=EmploymentPeriod(hired), week=4)
    accrued = {b.bucket: b.accrued for b in result.leave_balances}
    assert round(accrued[LeaveBucket.FERIE] * 12, 6) == Decimal(days)


def test_fixed_term_leave_follows_the_service() -> None:
    """2016-2018 art. 55(1)(a), PDF p. 61: six months before the 2026 renewal.

    This is a fixed-term first hire below three qualifying years: 26 x 6/12 = 13.
    """
    period = EmploymentPeriod(date(2026, 1, 1))
    term = FixedTerm(term_ends_on=date(2026, 6, 30))
    accrued = [
        {
            b.bucket: b.accrued
            for b in _run(2026, month, period=period, contract=term).leave_balances
        }[LeaveBucket.FERIE]
        for month in (1, 6)
    ]
    assert round(sum(accrued) * 3, 6) == 13
