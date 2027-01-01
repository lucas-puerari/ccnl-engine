"""The days an insured absence deducts, by the weekly rest of the worker."""

from __future__ import annotations

from dataclasses import replace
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
    # Saturday is free only when it would otherwise be payable.
    assert pay.deducted(
        date(2026, 10, 5), date(2026, 10, 10), frozenset({date(2026, 10, 10)})
    ) == (Decimal(5), Decimal(5))


_MONDAY = date(2026, 10, 5)
_TUESDAY = date(2026, 10, 6)
_WEDNESDAY = date(2026, 10, 7)
_WEEK = MonthPay(
    MonthlyPayChain(Decimal(2600), Decimal(0), ()),
    DailyQuota(
        DailyDivisorMethod.BY_26,
        Decimal(26),
        ordinary_days={_MONDAY: (_MONDAY,), _TUESDAY: (_TUESDAY, _WEDNESDAY)},
    ),
    0,
    Decimal("0.10"),
)


def test_ordinary_units_ignore_units_before_the_first_day() -> None:
    """Tuesday alone takes two €100 allocated days, not the prior Monday."""
    assert _WEEK.ordinary(_TUESDAY, _TUESDAY) == (Decimal(2), Decimal(200))


def test_taken_defaults_to_calendar_and_bounds_the_equivalent_week() -> None:
    """Tuesday is €100 by default, or two allocated units with a €150 cap."""
    pay = replace(_WEEK, room=Decimal(150))

    assert pay.taken(_TUESDAY, _TUESDAY) == (Decimal(1), Decimal(100))
    assert pay.taken(_TUESDAY, _TUESDAY, equivalent=False) == (Decimal(1), Decimal(100))
    assert pay.taken(_TUESDAY, _TUESDAY, equivalent=True) == (Decimal(2), Decimal(150))


@pytest.mark.parametrize(("net", "expected"), [(False, "40.00"), (True, "40.01")])
def test_ordinary_top_up_ceiling_rounds_on_the_selected_basis(
    net: bool, expected: str
) -> None:
    """Gross €100.015 exceeds €100.01 after rounding; both net to €90.01."""
    assert _WEEK.limit_ordinary_top_up(
        _TUESDAY, Decimal("40.01"), Decimal("100.01"), Decimal("60.005"), net_basis=net
    ) == Decimal(expected)
