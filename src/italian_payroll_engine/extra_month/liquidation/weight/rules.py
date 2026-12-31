"""The ratei a run computed on its own liquidates, at the hours they matured.

A year plan pays each rateo of a window at the hours of the stretch it
matured in (:func:`~italian_payroll_engine.extra_month.weight.rules.window_weight`).
A run computed on its own finds those hours in the state it opens with:
the hours-weighted ratei of each window up to its last day
(:attr:`~italian_payroll_engine.extra_month.balance.models.ExtraMonthWindow.weighted`),
and its own hours for the months after it, the final month included.  The
same state therefore liquidates the same amount in both.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.extra_month.balance.models import prior_weight
from italian_payroll_engine.extra_month.leave_share.rules import with_leave_share
from italian_payroll_engine.extra_month.weight.rules import window_weight

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import date

    from italian_payroll_engine.employment.fact.inputs import WorkPattern
    from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
    from italian_payroll_engine.extra_month.leave_share.rules import LeaveShare
    from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["hours_scale", "weighted_settlements"]

_ONE = Decimal(1)


def hours_scale(
    accrual: ExtraMonthAccrual,
    days: frozenset[date],
    prior: tuple[date, Decimal] | None,
    ratio: Decimal,
    leave: tuple[LeaveShare | None, WorkPattern | None] = (None, None),
) -> Decimal:
    """Return the factor that pays the ratei of ``accrual`` at their hours.

    Args:
        accrual: The ratei liquidated, counted with ``days`` not accruing.
        days: The days of the window that accrue nothing.
        prior: The last day recorded and the hours-weighted ratei of the
            window up to it, from the state; ``None`` pays every rateo at
            ``ratio``.
        ratio: The part-time ratio of the run.
        leave: The compulsory leave the CCNL pays a share of the ratei for,
            and the work pattern; the prior weight already holds the share
            of the months up to its day.

    Returns:
        The prior weight plus the ratei after its day at ``ratio`` and at
        the leave share, over the ratei times ``ratio``; ``1`` without a
        weight, a rateo or hours.
    """
    if prior is None or not accrual.accrued or not ratio:
        return _ONE
    rule, window = accrual.rule, accrual.window

    def counted(outside: frozenset[date]) -> ExtraMonthAccrual:
        own = days | outside
        return replace(
            accrual,
            months=rule.qualifying_months(
                window, ended_on=accrual.ended_on, non_accruing_days=own
            ),
            day_units=rule.day_units(
                window, ended_on=accrual.ended_on, non_accruing_days=own
            ),
            scale=_ONE,
        )

    def share(month: ExtraMonthAccrual, others: frozenset[date]) -> Decimal:
        return with_leave_share(month, days | others, *leave).scale

    weight = window_weight(counted, ((window.start, ratio),), prior, share)
    return weight.scale(ratio)


def weighted_settlements(
    accruals: tuple[ExtraMonthAccrual, ...],
    request: PeriodCalculationRequest,
    days: Callable[[ExtraMonthKind], frozenset[date]],
    leave: LeaveShare | None = None,
) -> tuple[ExtraMonthAccrual, ...]:
    """Return ``accruals`` each scaled to the hours its ratei matured at.

    Args:
        accruals: The ratei the run liquidates.
        request: The run, with the state it opens with and its hours.
        days: The days of each extra month that accrue nothing.
        leave: The compulsory leave the CCNL pays a share of the ratei for.

    Returns:
        Each accrual with the scale of :func:`hours_scale`; without a weight
        in the state, at the run's hours and the leave share of the window.
    """
    ratio = run_ratio(request)
    pattern = request.work_pattern

    def idle(accrual: ExtraMonthAccrual) -> frozenset[date]:
        window = accrual.window
        if pattern is None:
            return frozenset()
        return pattern.idle_days(window.start, window.end)

    def scaled(accrual: ExtraMonthAccrual) -> ExtraMonthAccrual:
        state = request.opening_state
        prior = prior_weight(state, accrual.kind, accrual.window.end.year, ratio)
        if prior is None:
            return with_leave_share(accrual, days(accrual.kind), leave, pattern)
        own = days(accrual.kind) | idle(accrual)
        scale = hours_scale(accrual, own, prior, ratio, (leave, pattern))
        return replace(accrual, scale=scale)

    return tuple(scaled(accrual) for accrual in accruals)


def run_ratio(request: PeriodCalculationRequest) -> Decimal:
    """Return the part-time ratio of the run.

    Returns:
        Weekly over full-time hours; ``1`` when either is not stated.
    """
    hours, full = request.weekly_hours, request.full_time_weekly_hours
    return _ONE if hours is None or full is None else hours.value / full.value
