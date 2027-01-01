"""Guard the half-table factor, daily boundary and the agreement opt-in."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def _school(start: int, end: int, *, ria: Decimal | None = None) -> Decimal:
    """Return the positive deduction from a dated suspension in March.

    Returns:
        The amount withheld from the month's salary.
    """
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, start),
            Decimal(160),
            end_date=date(2026, 3, end),
            reason="criminal_case_suspension",
            ria_monthly=ria,
        ),
        ccnl_id="istruzione-ricerca-aran",
        level_code="COLLABORATORE_SCOLASTICO",
        category=WorkerCategory.OPERAIO,
        weekly_hours=WeeklyHours(Decimal(36)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    return result.unpaid_absence_deduction


def test_factor_sign_and_daily_boundary() -> None:
    """Half of EUR 1,514.59 remains; EUR 88.80 accessory is lost."""
    assert _school(1, 31) == Decimal("846.09")
    assert _school(1, 10) == Decimal("282.03")
    assert _school(1, 11) == Decimal("310.23")
    assert _school(1, 10, ria=Decimal(60)) == Decimal("262.03")


def test_unconfigured_agreement_does_not_apply_the_rule() -> None:
    """A reason without a rule must not become a general 50% pay cut."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 10),
            Decimal(8),
            hourly_rate=Decimal(0),
            reason="criminal_case_suspension",
            no_pay_due=False,
            suspends_accrual=False,
        ),
    )
    assert result.unpaid_absence_deduction == Decimal(0)
