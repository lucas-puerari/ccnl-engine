"""The accrual window and employment days of a monthly rateo."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.models import MonthAccrualRule
from italian_payroll_engine.extra_month.monthly.rules import month_ratei
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)

_FOURTEENTH = ExtraMonthSchedule(
    kind=ExtraMonthKind.FOURTEENTH,
    name="Quattordicesima",
    payment_month=6,
    accrual_window_start_month=7,
)


@pytest.mark.parametrize(
    ("month", "window_end"),
    [(date(2026, 6, 15), date(2026, 6, 30)), (date(2026, 7, 15), date(2027, 6, 30))],
)
def test_monthly_rateo_belongs_to_the_july_to_june_window(
    month: date, window_end: date
) -> None:
    """June closes this year's window; July opens the window paid next June."""
    (accrual,) = month_ratei((_FOURTEENTH,), month, None, MonthAccrualRule())

    assert accrual.window.end == window_end
    assert accrual.accrued == 1


def test_monthly_rateo_does_not_count_days_before_hire() -> None:
    """18 to 31 July gives 14 employed days, below the 15-day threshold."""
    employment = EmploymentPeriod(date(2026, 7, 18))

    (accrual,) = month_ratei(
        (_FOURTEENTH,), date(2026, 7, 31), employment, MonthAccrualRule()
    )

    assert accrual.accrued == 0
