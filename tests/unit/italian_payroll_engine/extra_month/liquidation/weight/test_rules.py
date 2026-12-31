"""The scale that pays liquidated ratei at the hours they matured."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.liquidation.weight.rules import hours_scale
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)

_SCHEDULE = ExtraMonthSchedule(
    kind=ExtraMonthKind.THIRTEENTH,
    name="thirteenth",
    payment_month=12,
    accrual_window_start_month=1,
)
_YEAR = ExtraMonthAccrual.of(_SCHEDULE, 2026)
_HALF = Decimal("0.5")


def _every_day() -> frozenset[date]:
    return frozenset(
        date.fromordinal(day)
        for day in range(date(2026, 1, 1).toordinal(), date(2027, 1, 1).toordinal())
    )


def test_the_months_after_the_state_take_the_run_s_hours() -> None:
    """Six ratei weighing 6 at full time, six more at half: 9 over 6."""
    prior = (date(2026, 6, 30), Decimal(6))
    assert hours_scale(_YEAR, frozenset(), prior, _HALF) == Decimal(9) / 6


def test_no_weight_no_rateo_or_no_hours_is_one() -> None:
    """Nothing to weigh: the ratei are paid at the run's hours."""
    nothing = ExtraMonthAccrual.of(_SCHEDULE, 2026, non_accruing_days=frozenset())
    assert hours_scale(_YEAR, frozenset(), None, _HALF) == 1
    assert (
        hours_scale(_YEAR, frozenset(), (date(2026, 6, 30), Decimal(6)), Decimal(0))
        == 1
    )
    assert nothing.accrued == 12


def test_a_weight_recorded_before_the_window_counts_nothing() -> None:
    """A state of the year before: every rateo at the run's hours."""
    prior = (date(2025, 12, 31), Decimal(12))
    assert hours_scale(_YEAR, frozenset(), prior, _HALF) == 1
