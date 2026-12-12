"""The ratei a run computed on its own liquidates, at the hours they matured.

A year plan pays each rateo of a window at the hours of the stretch it
matured in (:func:`~ccnl_engine.employment.change.services.rateo_scale`).
A run computed on its own finds those hours in the state it opens with:
the hours-weighted ratei of each window up to its last day
(:attr:`~ccnl_engine.extra_month.balance.models.ExtraMonthWindow.weighted`),
and its own hours for the months after it, the final month included.  The
same state therefore liquidates the same amount in both.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.extra_month.balance.models import prior_weight
from ccnl_engine.extra_month.days import absence_days

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import date

    from ccnl_engine.extra_month.models import ExtraMonthAccrual
    from ccnl_engine.extra_month.schedule.models import ExtraMonthKind
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = ["hours_scale", "weighted_settlements"]

_ONE = Decimal(1)


def hours_scale(
    accrual: ExtraMonthAccrual,
    days: frozenset[date],
    prior: tuple[date, Decimal] | None,
    ratio: Decimal,
) -> Decimal:
    """Return the factor that pays the ratei of ``accrual`` at their hours.

    Args:
        accrual: The ratei liquidated, counted with ``days`` not accruing.
        days: The days of the window that accrue nothing.
        prior: The last day recorded and the hours-weighted ratei of the
            window up to it, from the state; ``None`` pays every rateo at
            ``ratio``.
        ratio: The part-time ratio of the run.

    Returns:
        The prior weight plus the ratei after its day at ``ratio``, over the
        ratei times ``ratio``; ``1`` without a weight, a rateo or hours.
    """
    if prior is None or not accrual.accrued or not ratio:
        return _ONE
    through, weighted = prior
    before = absence_days(accrual.window.start, through)
    if not before:
        weighted = Decimal(0)
    rule, window = accrual.rule, accrual.window
    after = replace(
        accrual,
        months=rule.qualifying_months(
            window, ended_on=accrual.ended_on, non_accruing_days=days | before
        ),
        day_units=rule.day_units(
            window, ended_on=accrual.ended_on, non_accruing_days=days | before
        ),
    ).accrued
    return (weighted + after * ratio) / (accrual.accrued * ratio)


def weighted_settlements(
    accruals: tuple[ExtraMonthAccrual, ...],
    request: PeriodCalculationRequest,
    days: Callable[[ExtraMonthKind], frozenset[date]],
) -> tuple[ExtraMonthAccrual, ...]:
    """Return ``accruals`` each scaled to the hours its ratei matured at.

    Args:
        accruals: The ratei the run liquidates.
        request: The run, with the state it opens with and its hours.
        days: The days of each extra month that accrue nothing.

    Returns:
        Each accrual with the scale of :func:`hours_scale`.
    """
    hours, full = request.weekly_hours, request.full_time_weekly_hours
    ratio = _ONE if hours is None or full is None else hours.value / full.value
    pattern = request.work_pattern

    def idle(accrual: ExtraMonthAccrual) -> frozenset[date]:
        window = accrual.window
        if pattern is None:
            return frozenset()
        return pattern.idle_days(window.start, window.end)

    return tuple(
        replace(
            accrual,
            scale=hours_scale(
                accrual,
                days(accrual.kind) | idle(accrual),
                prior_weight(
                    request.opening_state, accrual.kind, accrual.window.end.year
                ),
                ratio,
            ),
        )
        for accrual in accruals
    )
