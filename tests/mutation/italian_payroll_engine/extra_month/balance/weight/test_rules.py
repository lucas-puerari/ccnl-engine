"""The weight of the ratei of a window already liquidated."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.balance.weight.rules import liquidated_weight
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind


def test_ratei_liquidated_out_of_all_the_unweighted_ones_take_the_run_hours() -> None:
    """Two liquidated, two of unknown weight, half time: weight 1."""
    window = ExtraMonthWindow(
        ExtraMonthKind.THIRTEENTH,
        2026,
        date(2026, 6, 30),
        Decimal(6),
        liquidated=Decimal(2),
        unweighted=Decimal(2),
    )
    assert liquidated_weight(window, Decimal("0.5")) == 1
