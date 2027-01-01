"""The weight of the ratei of a window already liquidated."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.balance.weight.rules import (
    liquidated_weight,
    net_scale,
)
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


def test_net_scale_returns_original_when_no_ratei_are_left() -> None:
    """All two ratei were paid, so there is no remaining scale to compute."""
    window = ExtraMonthWindow(
        ExtraMonthKind.THIRTEENTH,
        2026,
        date(2026, 6, 30),
        Decimal(2),
        liquidated=Decimal(2),
        liquidated_weighted=Decimal(1),
    )

    assert net_scale(Decimal(1), Decimal(2), window, Decimal(1)) == Decimal(1)


def test_net_scale_subtracts_liquidated_weight_with_one_rateo_left() -> None:
    """Two ratei weigh two; one paid at half weight leaves 1.5 over one."""
    window = ExtraMonthWindow(
        ExtraMonthKind.THIRTEENTH,
        2026,
        date(2026, 6, 30),
        Decimal(2),
        liquidated=Decimal(1),
        liquidated_weighted=Decimal("0.5"),
    )

    assert net_scale(Decimal(1), Decimal(2), window, Decimal(1)) == Decimal("1.5")
