"""Agenti immobiliari FIAIP: the permits and the flexible week (2025 text).

Art. 105 (PDF pp. 70-71): 56 hours of permits and 32 of the ex festività a
year; not taken, "saranno pagati con la retribuzione di dicembre".  Art. 161
(p. 96): the hourly quota is the month over 168.  Art. 106 (p. 71): 45 minutes
of permits for each week up to 44 hours, 70 for each week up to 48.

Level IV, 1,782.68: 56 x 1,782.68 / 168 = 594.23 and 32 x / 168 = 339.56.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import FlexibilityWeekEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("agenti-immobiliari-fiaip")


def test_the_permits_not_taken_are_paid_with_december() -> None:
    """Twelve runs of 2026, no permit taken."""
    employer = EmployerProfile(headcount=Headcount(20), permit_carryover=False)
    opening = None
    for month in range(1, 13):
        result = commercio_run(
            month=month,
            employer=employer,
            ccnl_id="agenti-immobiliari-fiaip",
            level_code="IV",
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
            opening=opening,
        )
        opening = result.closing_state

    assert amounts(result, "leave_rol") == [Decimal("594.23")]
    assert amounts(result, "leave_ex_festivita") == [Decimal("339.56")]


@pytest.mark.parametrize(
    ("hours", "minutes"), [(44, 45), (48, 70)], ids=["44-hours", "48-hours"]
)
def test_a_flexible_week_earns_permits(hours: int, minutes: int) -> None:
    """The balance is kept in twelfths of an hour."""
    result = commercio_run(
        FlexibilityWeekEvent(date(2026, 3, 9), Decimal(hours)),
        ccnl_id="agenti-immobiliari-fiaip",
        level_code="IV",
    )
    leave = result.closing_state.accrual.leave
    assert leave is not None
    (earned,) = [b for b in leave.balances if b.bucket == "flessibilita"]

    assert earned.accrued_twelfths * 60 / 12 == minutes
