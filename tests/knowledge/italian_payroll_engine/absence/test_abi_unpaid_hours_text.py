"""ABI coordinated CCNL arts. 60 c. 12 and 114 c. 15, pp. 155 and 271.

The common daily rate is 1/360 of thirteen monthly payments and the overtime
hour is that daily rate over 7.4. The text does not expressly price an unpaid
absence: DECLARED READING applies this common rate rather than the old
unsourced 1/26. At level 3A1 in March 2026, 2742.34 / 204.92 is 13.38249;
a 7.4-hour day costs 99.03 versus 105.47 at 1/26 (EUR 6.44 less withheld).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_one_day_of_approved_unpaid_family_leave() -> None:
    """Art. 64 c. 3, signed p. 168: unpaid family leave.

    At 3A1 the ordinary common daily rate is 2,742.34 x 13 / 360 = 99.03.
    Approval and the one-year aggregate cap are not validated by this test.
    """
    day = date(2026, 3, 12)
    leave = AbsenceEvent(
        day,
        Decimal("7.4"),
        end_date=day,
        working_days=1,
        suspends_accrual=False,
        no_pay_due=True,
        reason="unpaid_family_leave",
    )
    result = _run("3A1", PayrollRun.regular(2026, 3), leave)
    assert result.unpaid_absence_deduction == Decimal("99.03")


def test_an_unpaid_personal_leave_hour_loses_only_the_common_hour() -> None:
    """Art. 64 c. 3, p. 168: personal leave is unpaid, 99.03 / 7.4 = 13.38.

    This checks deduction only, not the one-year aggregate entitlement.
    """
    day = date(2026, 3, 12)
    leave = AbsenceEvent(
        day,
        Decimal(1),
        end_date=day,
        no_pay_due=True,
        suspends_accrual=False,
        reason="unpaid_personal_leave",
    )
    result = _run("3A1", PayrollRun.regular(2026, 3), leave)
    assert result.unpaid_absence_deduction == Decimal("13.38")


def test_a_whole_month_of_unpaid_family_leave_loses_the_whole_salary() -> None:
    """Art. 64 c. 3, p. 168: March leave is unpaid: EUR 2,742.34 lost."""
    leave = AbsenceEvent(
        date(2026, 3, 1),
        Decimal("162.8"),
        end_date=date(2026, 3, 31),
        working_days=22,
        no_pay_due=True,
        suspends_accrual=True,
        reason="unpaid_family_leave",
    )
    result = _run("3A1", PayrollRun.regular(2026, 3), leave)
    assert result.unpaid_absence_deduction == Decimal("2742.34")


def test_a_disciplinary_suspension_withholds_one_day() -> None:
    """Art. 49 c. 1(c), p. 123: one unpaid day; 13 * 2742.34 / 360 = EUR 99.03."""
    day = date(2026, 3, 12)
    suspension = AbsenceEvent(
        day,
        Decimal("7.4"),
        end_date=day,
        working_days=1,
        suspends_accrual=False,
        no_pay_due=True,
        reason="disciplinary_suspension",
    )
    result = _run("3A1", PayrollRun.regular(2026, 3), suspension)
    assert result.unpaid_absence_deduction == Decimal("99.03")


def test_ten_days_of_disciplinary_suspension_at_the_signed_ceiling() -> None:
    """Art. 49 c. 1(c), p. 123: at most ten unpaid days.

    At 3A1 each day costs 2,742.34 x 13 / 360 = EUR 99.03;
    ten full scheduled days therefore withhold EUR 990.30. This scenario
    checks the amount at the ceiling, not refusal of an eleventh day.
    """
    suspension = AbsenceEvent(
        date(2026, 3, 2),
        Decimal(74),
        end_date=date(2026, 3, 13),
        working_days=10,
        suspends_accrual=False,
        no_pay_due=True,
        reason="disciplinary_suspension",
    )
    result = _run("3A1", PayrollRun.regular(2026, 3), suspension)
    assert result.unpaid_absence_deduction == Decimal("990.30")


@pytest.mark.parametrize(
    ("hours", "days", "expected"),
    [("1", None, "13.38"), ("7.4", 1, "99.03")],
    ids=["one-hour", "one-day"],
)
def test_an_unpaid_absence_uses_the_common_hour(
    hours: str, days: int | None, expected: str
) -> None:
    """The signed common-rate formula, not an unsourced 26-day divisor."""
    day = date(2026, 3, 12)
    absence = AbsenceEvent(
        day,
        Decimal(hours),
        end_date=day,
        working_days=days,
        suspends_accrual=False,
        no_pay_due=False,
    )
    result = _run("3A1", PayrollRun.regular(2026, 3), absence)
    assert result.unpaid_absence_deduction == Decimal(expected)
