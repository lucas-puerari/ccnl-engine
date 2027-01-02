"""ASSIV 2013 arts. 73 and 116: the work of the weekly rest day and of a holiday.

CCNL 2013-2015 of 8 April 2013 (PDF pp. 54 and 78-79).  Level 4 in April 2026:
1,468.88 a month, 56.4954 a day over 26 and 8.4906 an hour over 173 (art. 115).

- Art. 73: the rest day worked and recovered "entro il settimo giorno" adds 30%
  of the daily quota, 16.95; recovered later, 40%, 22.60.
- Art. 116 d and e: two hours past the daily time on the rest day at 35%,
  22.92; on a holiday at 40%, 23.77.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
    WorkEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")

_DAY = date(2026, 4, 12)


def _paid(*events: WorkEvent) -> Decimal:
    return commercio_run(
        *events,
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    ).period_gross


def _rest(service: str) -> HolidayWorkEvent:
    return HolidayWorkEvent(
        _DAY, hours=Decimal(8), kind=HolidayWorkKind.REST_DAY, service=service
    )


@pytest.mark.parametrize(
    ("event", "pay"),
    [
        (_rest("recovered"), "16.95"),
        (_rest("recovered_after_seven_days"), "22.60"),
        (OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.REST_DAY), "22.92"),
        (OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.HOLIDAY), "23.77"),
    ],
    ids=["recovered", "recovered-late", "overtime-rest-day", "overtime-holiday"],
)
def test_the_premium_of_a_rest_day_and_of_a_holiday(
    event: WorkEvent, pay: str
) -> None:
    """The amount the event adds to the month."""
    assert _paid(event) - _paid() == Decimal(pay)
