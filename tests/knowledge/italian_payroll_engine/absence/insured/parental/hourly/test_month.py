"""The hours of leave of the month of the run, and what the run asks of them."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    ParentalLeaveTaken,
)
from tests.integration.italian_payroll_engine.absence.insured.parental.test_handlers import (  # noqa: E501
    _amounts,
    _run,
)


def _leave(*days: date, hours: int, taken: int = 0) -> HourlyParentalLeaveEvent:
    """Return hours of leave of a child born on 1 June 2022.

    Returns:
        ``hours`` on each of ``days``, on 2400.00 of the month before.
    """
    return HourlyParentalLeaveEvent(
        tuple(LeaveHours(day, Decimal(hours)) for day in days),
        date(2022, 6, 1),
        ParentalLeaveTaken(taken, taken, taken),
        Decimal(8),
        parental_base_pay=InpsSicknessBase(Decimal(2400), Decimal(0)),
        local_hourly_agreement=False,
    )


@pytest.mark.census("studi-professionali-confprofessioni")
def test_hours_of_a_month_need_not_make_a_whole_day() -> None:
    """Studi art. 114, 174 hours for a month of leave: 5 hours are 5 / 5.8 of a day.

    Daily base 2400 / 30 + 2 x 2400 / 360 = 93.3333; 30% of 5 / 5.8 of it is 24.14.
    Level 3 is paid 1,706.37 over 170 hours: five are 50.19.
    """
    result = _run(
        _leave(date(2026, 3, 2), hours=5),
        ccnl_id="studi-professionali-confprofessioni",
        level_code="3",
    )

    assert _amounts(result) == {
        "absence_deduction": ("abs", Decimal("50.19")),
        "maternity_item": ("inps", Decimal("24.14")),
    }


@pytest.mark.parametrize("month", [3, 4])
def test_a_leave_over_two_months_asks_the_income_in_each(month: int) -> None:
    """31 March and 1 April, every month taken: 4 hours of 2,158.26 / 173, 49.90."""
    leave = _leave(date(2026, 3, 31), date(2026, 4, 1), hours=4, taken=90)

    result = _run(leave, month=month)

    assert _amounts(result) == {"absence_deduction": ("abs", Decimal("49.90"))}
    assert "parental_income_unknown" in {i.code for i in result.issues}


def test_without_the_month_before_the_leave_is_paid_on_the_run() -> None:
    """2,158.26 / 30 + 2,158.26 / 360 = 77.9372, one day at 30%: 23.38."""
    leave = _leave(date(2026, 3, 2), date(2026, 3, 3), hours=4)

    result = _run(replace(leave, parental_base_pay=None))

    assert _amounts(result)["maternity_item"] == ("inps", Decimal("23.38"))
    (issue,) = (i for i in result.issues if i.code == "parental_base_pay_unknown")
    assert (issue.capability, issue.fact) == ("parental_leave", "parental_base_pay")
