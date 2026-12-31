"""AFAM 2005 pp. 13, 22-23, 28, 31, 34; 2010 Art. 4 p. 5."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("afam-aran")


def _march(*events: AbsenceEvent, level: str = "ASSISTENTE") -> PeriodResult:
    """Run the month at the entry salary without opening balance adjustments.

    Returns:
        The March payroll result.
    """
    return commercio_run(
        *events,
        ccnl_id="afam-aran",
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        full_time_week_days=5,
    )


@pytest.mark.parametrize(
    ("reason", "hours", "whole_month", "suspends", "deduction"),
    [
        ("exam", 6, False, True, "90"),
        ("personal", 6, False, True, "90"),
        ("outside_appointment", 160, True, True, "1825.50"),
        ("unpaid_sabbatical", 160, True, True, "1825.50"),
        ("unrecovered_lateness", 1, False, False, "15"),
        ("temporary_appointment", 160, True, False, "1825.50"),
        ("disciplinary_suspension", 1, False, False, "15"),
    ],
    ids=[
        "exam",
        "personal",
        "outside-appointment",
        "sabbatical",
        "lateness",
        "term",
        "disciplinary",
    ],
)
def test_approved_unpaid_time(
    reason: str, hours: int, whole_month: bool, suspends: bool, deduction: str
) -> None:
    """March is 20,382.19 / 12 plus 126.98; a confirmed hour costs EUR 15."""
    event = AbsenceEvent(
        date(2026, 3, 1 if whole_month else 5),
        Decimal(hours),
        end_date=date(2026, 3, 31) if whole_month else None,
        no_pay_due=True,
        suspends_accrual=suspends,
        hourly_rate=None if whole_month else Decimal(15),
        reason=reason,
    )
    result = _march(event)
    assert gross_before_public_tfr(result) == Decimal("1825.50")
    assert result.unpaid_absence_deduction == Decimal(deduction)
    assert gross_before_public_tfr(result, paid=True) == Decimal("1825.50") - Decimal(
        deduction
    )
    if whole_month and suspends:
        assert all(balance.accrued == 0 for balance in result.leave_balances)
        ordinary = _march()
        assert [item.months for item in result.extra_months] == [
            item.months - 1 for item in ordinary.extra_months
        ]


@pytest.mark.parametrize(
    ("level", "gross"),
    [
        ("DOCENTE_PRIMA_FASCIA", "2754.69"),
        ("ASSISTENTE", "1825.50"),
    ],
    ids=["teacher", "safety-delegate"],
)
def test_approved_paid_hours_keep_ordinary_pay(level: str, gross: str) -> None:
    """Two approved paid hours stay on the timecard, not as a payroll event."""
    result = _march(level=level)
    assert result.unpaid_absence_deduction == 0
    assert gross_before_public_tfr(result, paid=True) == Decimal(gross)
