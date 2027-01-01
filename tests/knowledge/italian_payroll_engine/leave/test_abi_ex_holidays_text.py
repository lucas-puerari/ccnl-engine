"""ABI art. 61, signed coordinated PDF pp. 156-157, ex-holiday permits.

> Art. 38 c. 2(a), p. 93 identifies art. 61 despite the OCR heading.

The 2026 dates are 19 March, 14 May, 4 and 29 June and 4 November.
For an area worker on a five-day week each qualifying date earns 7.4
hours. Art. 61(3) pays an unused day by February of the next year at
13 monthly instalments times the last monthly pay divided by 360.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.events import AbsenceEvent, LeaveBucket, LeaveTakenEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("bancari-abi")


def test_qualifying_ex_holiday_credits_one_paid_day() -> None:
    """19 March 2026 is a Thursday: one qualifying day earns 7.4 hours."""
    result = commercio_run(ccnl_id="bancari-abi", level_code="3A1", month=3)
    balance = next(
        b for b in result.leave_balances if b.bucket is LeaveBucket.EX_FESTIVITA
    )
    assert balance.accrued == Decimal("7.4")


def test_higher_area_level_keeps_its_ex_holiday_credit() -> None:
    """The level-specific 3A4 leave rules also credit 7.4 hours on 19 March."""
    result = commercio_run(ccnl_id="bancari-abi", level_code="3A4", month=3)
    balance = next(
        b for b in result.leave_balances if b.bucket is LeaveBucket.EX_FESTIVITA
    )
    assert balance.accrued == Decimal("7.4")


def _credit(result: PeriodResult) -> Decimal:
    return next(
        (
            b.accrued
            for b in result.leave_balances
            if b.bucket is LeaveBucket.EX_FESTIVITA
        ),
        Decimal(0),
    )


def test_a_quadro_loses_the_first_qualifying_day_through_2026() -> None:
    """Art. 61(5) pp. 156-157: through June four 7.4h dates less one = 22.2h.

    19 March is the first eligible day and is not credited; 14 May is
    the second. Each remaining day is credited at seven hours and 24 min.
    """
    march = commercio_run(ccnl_id="bancari-abi", level_code="QD3", month=3)
    may = commercio_run(
        ccnl_id="bancari-abi",
        level_code="QD3",
        month=5,
        opening=march.closing_state,
    )
    june = commercio_run(
        ccnl_id="bancari-abi",
        level_code="QD3",
        month=6,
        opening=may.closing_state,
    )
    assert [_credit(result) for result in (march, may, june)] == [
        Decimal(0),
        Decimal("7.4"),
        Decimal("22.2"),
    ]


def test_36_hour_area_staff_waive_the_first_qualifying_day() -> None:
    """The area worker without banked reduction loses 7.4 hours once, not twice."""
    week = WeeklyHours(Decimal(36))
    march = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A4",
        month=3,
        full_time_weekly_hours=week,
    )
    may = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A4",
        month=5,
        full_time_weekly_hours=week,
        opening=march.closing_state,
    )
    fixed = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A4",
        month=3,
        full_time_weekly_hours=week,
        contract_type=FixedTerm(),
    )
    assert [_credit(result) for result in (march, may, fixed)] == [
        Decimal(0),
        Decimal("7.4"),
        Decimal("7.4"),
    ]


def test_the_quadro_reduction_ends_after_2026() -> None:
    """Art. 61(5) ends in 2026: Friday 19 March 2027 earns 7.4h."""
    employment = Employment(
        ccnl_id="bancari-abi",
        level_code="QD3",
        contract_type=Permanent(),
        roles=frozenset(),
        pension_fund=NoPensionFund(),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        tfr_treasury_fund=False,
    )
    result = regular_period(employment=employment, year=2027, month=3)
    assert _credit(result) == Decimal("7.4")


def test_a_quadro_whose_first_date_was_unpaid_loses_the_next_eligible_day() -> None:
    """Art. 61(1),(5): 19 March unpaid, 14 May is the first eligible date.

    Without this check a March absence could make the May 7.4h overcredit.
    """
    day = date(2026, 3, 19)
    absence = AbsenceEvent(
        day,
        Decimal("7.4"),
        end_date=day,
        working_days=1,
        no_pay_due=True,
        suspends_accrual=False,
        reason="unpaid_family_leave",
    )
    march = commercio_run(absence, ccnl_id="bancari-abi", level_code="QD3", month=3)
    may = commercio_run(
        ccnl_id="bancari-abi",
        level_code="QD3",
        month=5,
        opening=march.closing_state,
    )
    assert _credit(may) == Decimal(0)


def test_an_unpaid_abolished_day_is_not_credited() -> None:
    """Art. 61(1): no whole salary on 19 March, so no 7.4-hour permit."""
    day = date(2026, 3, 19)
    absence = AbsenceEvent(
        day,
        Decimal("7.4"),
        end_date=day,
        working_days=1,
        no_pay_due=True,
        suspends_accrual=False,
        reason="unpaid_family_leave",
    )
    result = commercio_run(absence, ccnl_id="bancari-abi", level_code="3A1", month=3)
    assert _credit(result) == Decimal(0)


def test_an_abolished_date_outside_the_ordinary_week_is_not_credited() -> None:
    """Art. 61(1): 29 June 2026 is Monday, outside a Tuesday-Saturday week.

    The Thursday 4 June still earns 7.4 hours; 29 June earns zero.
    """
    pattern = WorkPattern(
        weekday_hours=tuple(
            Decimal("7.4") if 1 <= day <= 5 else Decimal(0) for day in range(7)
        )
    )
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        month=6,
        work_pattern=pattern,
    )
    assert _credit(result) == Decimal("7.4")


def test_ex_holiday_taken_preserves_monthly_pay() -> None:
    """Taking the 19 March day preserves 2742.34 + 2 * 24.77 = 2791.88."""
    result = commercio_run(
        LeaveTakenEvent(date(2026, 3, 19), LeaveBucket.EX_FESTIVITA, Decimal("7.4")),
        ccnl_id="bancari-abi",
        level_code="3A1",
        month=3,
    )
    assert result.period_gross == Decimal("2791.88")


def test_unused_ex_holiday_is_paid_in_february() -> None:
    """2025 last pay 2715.28 + 2 * 24.77 = 2764.82; *13/360 = 99.84."""
    left = (
        LeaveBalance(LeaveBucket.EX_FESTIVITA, 2025, Decimal("7.4") * 12, Decimal(0)),
    )
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        month=2,
        opening=fresh_tax_year(2026, leave_balances=left),
    )
    assert amounts(result, "leave_") == [Decimal("99.84")]


@pytest.mark.parametrize(
    ("level", "patron", "expected"),
    [("3A4", None, "37"), ("QD3", None, "29.6"), ("3A4", "06-29", "29.6")],
)
def test_annual_ex_holiday_credit_includes_november_unless_a_patron_day(
    level: str, patron: str | None, expected: str
) -> None:
    """Art. 61(1,4,5), pp. 156-157: five dates x 7.4 = 37 hours.

    One date is waived by a quadro through 2026 (4 x 7.4 = 29.6).
    The 29 June patron holiday is not abolished: four dates also give 29.6.
    """
    opening = None
    for month in (3, 5, 6, 11):
        result = commercio_run(
            ccnl_id="bancari-abi",
            level_code=level,
            month=month,
            employer=EmployerProfile(headcount=Headcount(20), patron_saint_day=patron),
            opening=opening,
        )
        opening = result.closing_state
    assert _credit(result) == Decimal(expected)


@pytest.mark.parametrize(("level", "expected"), [("3A4", "119.42"), ("QD3", "157.30")])
def test_level_and_quadro_deadlines_use_pay_before_the_new_step(
    level: str, expected: str
) -> None:
    """Art. 61(3), p. 156: value one day at December salary x 13/360.

    3A4: 3306.90 x 13/360 = 119.42 (not February's 121.20 with a new
    49.54 step). QD3: 4356.02 x 13/360 = 157.30 (not 161.26 after 109.61).
    """
    left = (LeaveBalance(LeaveBucket.EX_FESTIVITA, 2025, Decimal("88.8"), Decimal(0)),)
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code=level,
        month=2,
        opening=fresh_tax_year(2026, leave_balances=left),
        seniority=SeniorityFact(49, date(2026, 2, 1), SenioritySource.EMPLOYER_RECORDS),
    )
    assert amounts(result, "leave_") == [Decimal(expected)]
    cashout = next(d for d in result.decisions if d.amount == Decimal(expected))
    assert cashout.source is not None
    assert cashout.source.section == "Art. 61 c. 3"
