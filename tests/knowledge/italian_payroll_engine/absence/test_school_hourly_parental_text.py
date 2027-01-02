"""School hourly parental leave uses the statutory half-day criterion."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    LeaveHours,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def test_school_hourly_parental_leave_uses_average_scheduled_day() -> None:
    """School art. 34, PDF pp. 54-55, has no fixed six-hour equivalent.

    D.Lgs. 151/2001 art. 32(1-ter): four hours are half the stated
    eight-hour average day, not 4/6. The two half-days complete the
    thirtieth day: the month keeps EUR 1,514.59 + 88.80 = 1,603.39.
    """
    result = commercio_run(
        HourlyParentalLeaveEvent(
            tuple(LeaveHours(date(2026, 3, d), Decimal(4)) for d in (10, 11)),
            date(2025, 6, 1),
            ParentalLeaveTaken(0, 0, 0),
            Decimal(8),
            protection_ended_on=date(2025, 9, 1),
            local_hourly_agreement=False,
            topped_up_days_before=Decimal(29),
        ),
        ccnl_id="istruzione-ricerca-aran",
        level_code="COLLABORATORE_SCOLASTICO",
        category=WorkerCategory.OPERAIO,
    )
    assert gross_before_public_tfr(result, paid=True) == Decimal("1603.39")
    assert [
        (i.code, i.blocks)
        for i in result.issues
        if i.code == "parental_hourly_general_criterion"
    ] == [("parental_hourly_general_criterion", False)]
