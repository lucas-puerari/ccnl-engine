"""ABI coordinated arts. 38(2)(d), 69(3), 87(2), signed pp. 95, 180, 216."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_exam_preparation_days_keep_pay() -> None:
    """Art. 69(3), p. 180: five paid graduation days, not unpaid absence.

    At 3A1, withholding one 7.4-hour day would cost EUR 99.03;
    an approved graduation permission keeps EUR 2,742.34.
    """
    day = date(2026, 3, 10)
    deducted = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        AbsenceEvent(day, Decimal("7.4"), end_date=day, working_days=1),
    )
    approved = _run("3A1", PayrollRun.regular(2026, 3))
    assert approved.period_gross == Decimal("2742.34")
    assert approved.unpaid_absence_deduction == 0
    assert deducted.unpaid_absence_deduction == Decimal("99.03")


def test_part_time_study_hours_keep_the_part_time_month() -> None:
    """Art. 38(2)(d), p. 95: half of 20 study hours is ten paid hours.

    An approved five-hour study day during a half-time worker's shift
    retains EUR 1,371.17 rather than losing EUR 66.91.
    Art. 38 c. 12, p. 97: 18.5 / 37 times 2,742.34 is that month.
    """
    hours = WeeklyHours(Decimal("18.5"))
    month = PayrollRun.regular(2026, 3)
    approved = _run("3A1", month, weekly_hours=hours)
    deducted = _run(
        "3A1",
        month,
        AbsenceEvent(date(2026, 3, 10), Decimal(5), reason="study"),
        weekly_hours=hours,
    )
    assert approved.period_gross == Decimal("1371.17")
    assert approved.unpaid_absence_deduction == 0
    assert deducted.unpaid_absence_deduction == Decimal("66.91")


def test_employer_notice_job_search_keeps_pay() -> None:
    """Art. 87(2), p. 216: two hours a working day of employer notice.

    Five approved days of search retain the EUR 2,742.34 monthly 3A1 pay;
    ten hours wrongly recorded as unpaid would cost EUR 133.82.
    """
    month = PayrollRun.regular(2026, 3)
    approved = _run("3A1", month)
    deducted = _run(
        "3A1", month, AbsenceEvent(date(2026, 3, 10), Decimal(10), reason="job_search")
    )
    assert approved.period_gross == Decimal("2742.34")
    assert approved.unpaid_absence_deduction == 0
    assert deducted.unpaid_absence_deduction == Decimal("133.82")
