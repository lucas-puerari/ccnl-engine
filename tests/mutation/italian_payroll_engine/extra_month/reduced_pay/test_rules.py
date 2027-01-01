"""Which reduced days take a part of a rateo, and how much."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.days.rules import absence_days
from italian_payroll_engine.extra_month.reduced_pay.rules import with_reduced_pay
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from italian_payroll_engine.inputs import EmploymentPeriod

_TREDICESIMA = ExtraMonthSchedule(ExtraMonthKind.THIRTEENTH, "tredicesima", 12)
_HALF = Decimal("0.5")


def test_a_month_of_fifteen_days_counted_from_its_first_day() -> None:
    """1-15 June earns a rateo: 15 days at half pay lose 15 x 0.5 / 30 = 0.25."""
    accrual = ExtraMonthAccrual.of(
        _TREDICESIMA,
        2026,
        EmploymentPeriod(date(2026, 6, 1), date(2026, 6, 15)),
    )
    shares = dict.fromkeys(absence_days(date(2026, 6, 1), date(2026, 6, 15)), _HALF)
    assert round(with_reduced_pay(accrual, shares).scale, 10) == Decimal("0.75")


def test_a_reduced_day_of_a_suspended_month_costs_no_rateo_of_the_others() -> None:
    """July suspended to the 20th earns nothing: its reduced day is free."""
    suspended = absence_days(date(2026, 7, 1), date(2026, 7, 20))
    accrual = ExtraMonthAccrual.of(_TREDICESIMA, 2026, non_accruing_days=suspended)
    shares = {date(2026, 7, 25): _HALF}
    assert with_reduced_pay(accrual, shares, suspended) == accrual


def test_losing_every_rateo_leaves_none() -> None:
    """One rateo accrued and one already lost: nothing is due."""
    june = ExtraMonthAccrual.of(
        _TREDICESIMA,
        2026,
        EmploymentPeriod(date(2026, 6, 1), date(2026, 6, 30)),
    )
    result = with_reduced_pay(june, {}, prior_lost_ratei=Decimal(1))
    assert (result.accrued, result.fraction) == (Decimal(0), Decimal(0))
