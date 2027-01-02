"""Tests for extra month accrual boundaries."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)

_SCHEDULE = ExtraMonthSchedule(
    kind=ExtraMonthKind.THIRTEENTH,
    name="tredicesima",
    payment_month=12,
    accrual_window_start_month=1,
)


def test_termination_limits_unknown_days_to_service() -> None:
    """Unknown July days cannot affect accrual after June termination."""
    employment = EmploymentPeriod(date(2026, 1, 1), date(2026, 6, 10))
    accrual = ExtraMonthAccrual.of(
        _SCHEDULE, 2026, employment, unknown_days=frozenset({date(2026, 7, 1)})
    )
    assert accrual.months == 5
    assert not accrual.undetermined
    assert accrual.partial_months == 1


def test_fraction_above_one_is_rejected() -> None:
    """A full extra month cannot exceed one month's salary."""
    window = _SCHEDULE.accrual_window(2026, None)
    with pytest.raises(ValueError, match="max_fraction"):
        ExtraMonthAccrual(
            ExtraMonthKind.THIRTEENTH, window, 1, max_fraction=Decimal("1.5")
        )
