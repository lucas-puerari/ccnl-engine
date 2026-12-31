"""Local Authority annual leave, in working days and credited twelfths.

2022-2024 Art. 28(2-5), PDF p. 39: 28/32 days for five/six-day weeks,
26/30 during the first three years of public service. Art. 28(7), p. 40:
more than 15 days credit one twelfth. Art. 52(1)(a), p. 71 covers fixed
terms. The 2025-2027 Art. 30, pp. 39-41, takes effect on 1 January 2027
and no longer gives a reduced entry entitlement.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("funzioni-locali-aran")

_HIRED = date(2026, 1, 1)


def _credit(
    hired: date,
    *,
    year: int = 2026,
    month: int = 3,
    ended: date | None = None,
    term: date | None = None,
    week: int = 5,
    pattern: tuple[Decimal, ...] | None = None,
    public_since: date | None = None,
) -> Decimal:
    """Return the ferie days earned on a payroll with an empty opening balance.

    Returns:
        The credited leave days, not a monetary cashout.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id="funzioni-locali-aran",
                level_code="ISTRUTTORI",
                contract_type=Permanent()
                if term is None
                else FixedTerm(term_ends_on=term),
                employment_period=EmploymentPeriod(hired, ended),
                seniority=SeniorityFact.since(
                    public_since or hired, SenioritySource.EMPLOYER_RECORDS
                ),
                full_time_week_days=week,
                full_time_weekly_hours=WeeklyHours(Decimal(36)),
                weekly_hours=WeeklyHours(
                    Decimal(36) if pattern is None else sum(pattern, Decimal(0))
                ),
                work_pattern=None
                if pattern is None
                else WorkPattern(weekday_hours=pattern),
            ),
            employer=EmployerProfile(Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    return result.closing_state.accrual.leave.balance(LeaveBucket.FERIE, year).accrued


@pytest.mark.parametrize(
    ("week", "months", "days"),
    [(5, 35, 26), (5, 36, 28), (6, 35, 30), (6, 36, 32)],
    ids=["five-entry", "five-established", "six-entry", "six-established"],
)
def test_annual_entitlement_uses_recognised_public_service(
    week: int, months: int, days: int
) -> None:
    """One March twelfth, using prior public service even with a new employer."""
    start = date(2023, 3 if months == 36 else 4, 1)
    assert _credit(_HIRED, week=week, public_since=start) == Decimal(days) / 12


@pytest.mark.parametrize(
    ("hire", "year", "annual"),
    [(2026, 2026, "20.8"), (2020, 2026, "22.4"), (2027, 2027, "22.4")],
    ids=["entry", "established", "after-entry-tier"],
)
def test_compressed_week_counts_four_fifths_of_five_day_leave(
    hire: int, year: int, annual: str
) -> None:
    """Art. 22(3), p. 34: either 26 or 28 times 4/5, earned in twelfths."""
    assert _credit(date(hire, 1, 1), year=year, week=4) == Decimal(annual) / 12


def test_compressed_week_does_not_reduce_monthly_salary() -> None:
    """Art. 22(1), p. 33: the worker still serves 36 hours, not 4/5 time."""
    result = commercio_run(
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        full_time_week_days=4,
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
        weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert [i.amount for i in result.pay_items if i.kind == "base_salary_earning"] == [
        Decimal("2019.63")
    ]


@pytest.mark.parametrize(("week", "days"), [(5, 28), (6, 32)], ids=["five", "six"])
def test_2027_removes_entry_reduction(week: int, days: int) -> None:
    """One full January earns the unreduced annual entitlement over twelve."""
    assert _credit(_HIRED, year=2027, month=1, week=week) == Decimal(days) / 12


@pytest.mark.parametrize(
    ("last", "days"), [(15, 0), (16, 28)], ids=["15-days", "16-days"]
)
def test_termination_month_requires_strictly_more_than_fifteen_days(
    last: int, days: int
) -> None:
    """March 1-15 credits nothing; through March 16 credits 28/12."""
    assert _credit(date(2020, 1, 1), ended=date(2026, 3, last)) == Decimal(days) / 12


@pytest.mark.parametrize(
    ("first", "days"), [(16, 26), (17, 0)], ids=["16-days", "15-days"]
)
def test_first_fixed_term_credits_only_the_served_month(first: int, days: int) -> None:
    """March 16-31 credits 26/12; March 17-31 credits nothing."""
    assert _credit(date(2026, 3, first), term=date(2026, 10, 31)) == Decimal(days) / 12


@pytest.mark.parametrize(
    ("pattern", "annual"),
    [
        (("7.2", "7.2", "7.2", "0", "0", "0", "0"), "16.8"),
        (("4.32", "4.32", "4.32", "4.32", "4.32", "0", "0"), "28"),
    ],
    ids=["vertical", "horizontal"],
)
def test_part_time_leave_counts_working_days(
    pattern: tuple[str, ...], annual: str
) -> None:
    """Art. 55(9-9-bis), pp. 77-78: 28 x 3/5/12 vs. 28/12 for the same hours."""
    hours = tuple(map(Decimal, pattern))
    assert _credit(date(2020, 1, 1), pattern=hours) == Decimal(annual) / 12
