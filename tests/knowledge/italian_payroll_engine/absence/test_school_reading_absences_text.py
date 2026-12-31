"""School 2007 pp. 27, 30, 46, 56 and January 2024 pp. 57, 68, 81, 89."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, Permanent
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


@pytest.mark.parametrize(
    (
        "reason",
        "hours",
        "whole_month",
        "suspends",
        "teacher",
        "short_term",
        "deduction",
    ),
    [
        ("exam", 6, False, True, True, True, "90"),
        ("personal", 6, False, True, True, True, "90"),
        ("teacher_appointment", 160, True, False, True, False, "2310.69"),
        ("destination_probation", 160, True, False, False, False, "1603.39"),
        ("ata_appointment", 160, True, False, False, False, "1603.39"),
        ("unrecovered_hours", 2, False, False, False, False, "30"),
        ("work_elsewhere", 160, True, False, False, False, "1603.39"),
        ("university_secondment", 160, True, False, True, False, "2310.69"),
        ("unrecovered_lateness", 1, False, False, False, False, "15"),
    ],
    ids=[
        "exam",
        "personal",
        "teacher-appointment",
        "probation",
        "ata-appointment",
        "unrecovered-hours",
        "other-work",
        "secondment",
        "lateness",
    ],
)
def test_approved_unpaid_time(
    reason: str,
    hours: int,
    whole_month: bool,
    suspends: bool,
    teacher: bool,
    short_term: bool,
    deduction: str,
) -> None:
    """Teacher: 25,267.04 / 12 plus 205.10; ATA: 18,175.08 / 12 plus 88.80."""
    event = AbsenceEvent(
        date(2026, 3, 1 if whole_month else 5),
        Decimal(hours),
        end_date=date(2026, 3, 31) if whole_month else None,
        no_pay_due=True,
        suspends_accrual=suspends,
        hourly_rate=None if whole_month else Decimal(15),
        reason=reason,
    )
    result = commercio_run(
        event,
        ccnl_id="istruzione-ricerca-aran",
        level_code="DOCENTE_SECONDARIA" if teacher else "COLLABORATORE_SCOLASTICO",
        contract_type=FixedTerm(renewals=0) if short_term else Permanent(),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        full_time_week_days=5,
    )
    gross = Decimal("2310.69" if teacher else "1603.39")
    assert gross_before_public_tfr(result) == gross
    assert result.unpaid_absence_deduction == Decimal(deduction)
    assert gross_before_public_tfr(result, paid=True) == gross - Decimal(deduction)


@pytest.mark.parametrize("reason", ["exam", "personal"])
def test_short_leave_interrupts_payroll_accrual(reason: str) -> None:
    """Sixteen March days less one unpaid day leaves fifteen, below the cutoff."""
    event = AbsenceEvent(
        date(2026, 3, 16),
        Decimal(6),
        no_pay_due=True,
        suspends_accrual=True,
        hourly_rate=Decimal(15),
        reason=reason,
    )
    for absence, months in ((event, 0), (replace(event, suspends_accrual=False), 1)):
        result = commercio_run(
            absence,
            ccnl_id="istruzione-ricerca-aran",
            level_code="DOCENTE_SECONDARIA",
            contract_type=FixedTerm(renewals=0),
            employment_period=EmploymentPeriod(date(2026, 3, 16)),
            full_time_week_days=5,
        )
        assert result.unpaid_absence_deduction == Decimal(90)
        assert [item.months for item in result.extra_months] == [months]
        assert [balance.accrued for balance in result.leave_balances] == [
            Decimal(30 * months) / 12
        ]
