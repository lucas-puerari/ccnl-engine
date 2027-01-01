"""The scale of an extra-month accrual is above zero."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.schedule.models import (
    AccrualWindow,
    ExtraMonthKind,
)

_WINDOW = AccrualWindow(date(2026, 1, 1), date(2026, 1, 1), date(2026, 12, 31))


def _accrual(scale: str) -> ExtraMonthAccrual:
    return ExtraMonthAccrual(
        ExtraMonthKind.THIRTEENTH, _WINDOW, 6, scale=Decimal(scale)
    )


@pytest.mark.parametrize("scale", ["0", "-0.5"])
def test_a_scale_of_zero_or_below_is_refused(scale: str) -> None:
    """A share of nothing is no share."""
    with pytest.raises(ValueError, match="scale must be above zero"):
        _accrual(scale)


def test_the_smallest_share_is_accepted() -> None:
    """Any positive scale holds."""
    assert _accrual("0.01").scale == Decimal("0.01")
