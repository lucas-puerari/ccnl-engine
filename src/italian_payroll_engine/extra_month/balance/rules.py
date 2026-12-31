"""The ratei a recorded window leaves to pay, and the weight they carry.

A window imported from another payroll (``days_known`` false) states the
ratei matured up to its ``through`` day, not the days behind them: they
replace the months the rule counts up to that day.  The days the window
records after the import (an absence that suspends accrual) count the
same way on both sides, so a month suspended after a takeover is taken
out once.  The hours-weighted ratei the state records are a weight of
these reconciled ratei, so a scale of the ratei counted is brought back
to them before the ratei already paid are taken out.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.extra_month.balance.models import prior_weight
from italian_payroll_engine.extra_month.balance.weight.rules import net_scale

if TYPE_CHECKING:
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
    from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow

__all__ = [
    "reconciled_scale",
    "window_matured",
    "with_weighted_balance",
    "with_window_balance",
]

_ZERO = Decimal(0)


def _window(
    accrual: ExtraMonthAccrual, windows: tuple[ExtraMonthWindow, ...]
) -> ExtraMonthWindow | None:
    return next(
        (
            w
            for w in windows
            if w.kind is accrual.kind and w.payment_year == accrual.window.end.year
        ),
        None,
    )


def window_matured(
    accrual: ExtraMonthAccrual, windows: tuple[ExtraMonthWindow, ...]
) -> Decimal:
    """Return the ratei matured in the window of ``accrual``, reconciled.

    Returns:
        The ratei ``accrual`` counts, less those an imported window does
        not state up to its day; the ratei already paid are still in.
    """
    window = _window(accrual, windows)
    if window is None or window.days_known or window.through < accrual.window.start:
        return accrual.accrued
    span = replace(accrual.window, end=min(window.through, accrual.window.end))
    # The days the count of the accrual left out, the idle months included.
    days = frozenset(window.non_accruing_days) | accrual.idle_days
    rule = accrual.rule
    counted = rule.qualifying_months(span, non_accruing_days=days) + rule.day_units(
        span, non_accruing_days=days
    )
    return max(accrual.accrued - max(counted - window.matured, _ZERO), _ZERO)


def reconciled_scale(
    scale: Decimal, accrual: ExtraMonthAccrual, windows: tuple[ExtraMonthWindow, ...]
) -> Decimal:
    """Return ``scale``, a weight over the ratei counted, over the reconciled ones.

    Returns:
        ``scale`` times the ratei counted over the reconciled ones; ``scale``
        when the two agree or nothing matured.
    """
    matured = window_matured(accrual, windows)
    if not matured or matured == accrual.accrued:
        return scale
    return scale * accrual.accrued / matured


def with_window_balance(
    accrual: ExtraMonthAccrual, windows: tuple[ExtraMonthWindow, ...]
) -> ExtraMonthAccrual:
    """Return ``accrual`` net of what the recorded window says.

    Returns:
        ``accrual`` unchanged without a window of its extra month and year;
        else the reconciled ratei (:func:`window_matured`) less those
        already ``liquidated``, never below zero.
    """
    window = _window(accrual, windows)
    if window is None:
        return accrual
    total = max(window_matured(accrual, windows) - window.liquidated, _ZERO)
    months = int(total)
    return replace(accrual, months=months, day_units=total - months)


def with_weighted_balance(
    accrual: ExtraMonthAccrual,
    windows: tuple[ExtraMonthWindow, ...],
    history: PeriodState | None,
    paid: Decimal = Decimal(1),
) -> ExtraMonthAccrual:
    """Return :func:`with_window_balance` of ``accrual``, its scale reconciled.

    Args:
        accrual: The ratei counted, scaled to their hours.
        windows: The windows of the state the run opens with.
        history: The state whose recorded weight the scale holds, a weight
            of the reconciled ratei (:func:`reconciled_scale`); ``None``, or
            no weight of the window in it, leaves the scale as it is.
        paid: The part-time ratio of the run that pays the ratei: the weight
            of those already liquidated comes out at it (:func:`net_scale`).

    Returns:
        The ratei left to pay, at their hours.
    """
    year = accrual.window.end.year
    if prior_weight(history, accrual.kind, year) is not None:
        scale = reconciled_scale(accrual.scale, accrual, windows)
        matured = window_matured(accrual, windows)
        scale = net_scale(scale, matured, _window(accrual, windows), paid)
        accrual = replace(accrual, scale=scale)
    return with_window_balance(accrual, windows)
