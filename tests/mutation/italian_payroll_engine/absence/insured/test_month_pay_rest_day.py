"""The days an insured absence deducts, by the weekly rest of the worker."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.term.rules import DailyQuota

_SATURDAY, _SUNDAY = 5, 6


@pytest.mark.parametrize(
    ("rest", "units"), [(_SUNDAY, 6), (_SATURDAY, 5)], ids=["sunday", "saturday"]
)
def test_the_rest_day_is_not_deducted(rest: int, units: int) -> None:
    """Monday 5 to Saturday 10 October 2026, 26 euros a month: one a day."""
    pay = MonthPay(
        chain=MonthlyPayChain(base=Decimal(26), seniority=Decimal(0), allowances=()),
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26), rest_day=rest),
        extra_months=2,
        employee_rate=Decimal(0),
    )

    assert pay.deducted(date(2026, 10, 5), date(2026, 10, 10)) == (
        Decimal(units),
        Decimal(units),
    )
