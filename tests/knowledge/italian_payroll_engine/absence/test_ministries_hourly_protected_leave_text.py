"""Hourly contractual leave in September for a public Assistenti worker."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    LeaveHours,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("funzioni-centrali-aran")
_CCNL = "funzioni-centrali-aran"
_DAY = date(2026, 9, 14)


def _amounts(result: PeriodResult) -> tuple[Decimal, Decimal]:
    """Read leave postings.

    Returns:
        The leave debit and its employer-paid offset.
    """
    deductions, credits = "absence_deduction", "absence_integration_item"
    return (
        sum((i.amount for i in result.pay_items if i.kind == deductions), Decimal(0)),
        sum((i.amount for i in result.pay_items if i.kind == credits), Decimal(0)),
    )


@pytest.mark.parametrize(
    ("before", "paid"),
    [
        pytest.param("29", "35.28", id="full-day"),
        pytest.param("29.5", "22.93", id="half-top-up"),
    ],
)
def test_half_time_parental_hours_count_as_one_day(before: str, paid: str) -> None:
    """c246097 art. 26(7) p. 37: 6 x .50 = 3 hours for one paid day.

    September salary 917.28 at half time. The ordinary hourly rate stays
    1834.56/156 = 11.76, so 3 x 11.76 = 35.28 off. With half a topped-up
    day left and enhanced leave exhausted, the offset is 35.28 x .65 = 22.93.
    """
    result = commercio_run(
        HourlyParentalLeaveEvent(
            (LeaveHours(_DAY, Decimal(3)),),
            date(2024, 8, 1),
            ParentalLeaveTaken(60, 90, 0),
            Decimal("3.6"),
            protection_ended_on=date(2025, 1, 1),
            topped_up_days_before=Decimal(before),
            local_hourly_agreement=False,
        ),
        month=9,
        ccnl_id=_CCNL,
        level_code="ASSISTENTI",
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert _amounts(result) == (Decimal("35.28"), Decimal(paid))


def test_hourly_violence_leave_uses_half_of_prior_daily_hours() -> None:
    """c151362 art. 27(5) p. 35: state half of 7.2 h from the prior month.

    The 3.6 h consume the last half-day and pay 3.6 x 11.76 = 42.34.
    """
    result = commercio_run(
        GenderViolenceLeaveEvent(
            hours=(LeaveHours(_DAY, Decimal("3.6")),),
            days_taken_before=Decimal("89.5"),
        ),
        month=9,
        ccnl_id=_CCNL,
        level_code="ASSISTENTI",
    )
    assert _amounts(result) == (Decimal("42.34"), Decimal("42.34"))
