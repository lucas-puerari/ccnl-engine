"""The extra-month windows a run leaves in the state.

A regular or termination run records, for each extra month of the CCNL
calendar, the window its month falls in: the ratei matured by the end of the
month, counted by the CCNL month rule as the payslip prints them, and the
days of the window that accrue nothing, those of the earlier runs (from the
state) and those of the run.  An extra-month run pays its window, which
leaves the state; so do the windows an employment ending in the month
liquidates.
"""

from __future__ import annotations

import calendar
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.calendar.services import standard_calendar
from ccnl_engine.employment.period.inputs import EmploymentPeriod
from ccnl_engine.extra_month.balance.models import ExtraMonthWindow
from ccnl_engine.extra_month.models import ExtraMonthAccrual
from ccnl_engine.extra_month.qualification.services import (
    month_accrual_rule,
    non_accruing_days,
    unknown_accrual_days,
)
from ccnl_engine.extra_month.schedule.models import ExtraMonthKind
from ccnl_engine.extra_month.services import run_schedule
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from ccnl_engine.extra_month.schedule.models import ExtraMonthSchedule
    from ccnl_engine.period.context.services import RunContext

__all__ = ["run_windows"]

_PAYING = frozenset({RunKind.REGULAR, RunKind.TERMINATION})
_EXTRA = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})


def run_windows(ctx: RunContext) -> tuple[ExtraMonthWindow, ...] | None:
    """Return the extra-month windows of the state after the run.

    Returns:
        ``None`` to keep those of the opening state (a run with no month);
        without the window an extra-month run pays; ``()`` when the
        employment ends in the month of a regular or termination run; else
        the window each extra month's month falls in, updated, with the
        unpaid windows of the state kept.
    """
    request = ctx.request
    run = request.run
    accrual = request.opening_state.accrual
    windows = accrual.extra_month_windows
    if run is None:
        return None
    if run.run_kind in _EXTRA:
        return tuple(
            w
            for w in windows
            if (w.kind.value, w.payment_year) != (run.run_kind.value, run.year)
        )
    if run.run_kind not in _PAYING:
        return None
    month_end = date(run.year, run.month, calendar.monthrange(run.year, run.month)[1])
    period = request.employment_period
    if (
        period is not None
        and period.ended_on is not None
        and period.ended_on <= month_end
    ):
        return ()
    paid = {(r.kind.value, r.year) for r in accrual.competence_runs if r.kind in _EXTRA}
    previous = {(w.kind, w.payment_year): w for w in windows}
    extras = standard_calendar(
        ctx.contract.ccnl, run.year, ctx.contract.tctx.competence
    ).extra_months
    current = (_window(ctx, extra, month_end, previous) for extra in extras)
    updated = {
        (w.kind, w.payment_year): w
        for w in current
        if (w.kind.value, w.payment_year) not in paid
    }
    kept = {k: w for k, w in previous.items() if (k[0].value, k[1]) not in paid}
    merged = {**kept, **updated}
    return tuple(merged[k] for k in sorted(merged, key=lambda k: (k[1], k[0].value)))


def _window(
    ctx: RunContext,
    extra: ExtraMonthSchedule,
    month_end: date,
    previous: dict[tuple[ExtraMonthKind, int], ExtraMonthWindow],
) -> ExtraMonthWindow:
    """Return the window of ``extra`` the month of the run falls in.

    Returns:
        The ratei matured by ``month_end`` with the days of the window that
        accrue nothing, the state's and the run's.
    """
    request = ctx.request
    payment_year = (
        month_end.year if month_end.month <= extra.payment_month else month_end.year + 1
    )
    schedule = run_schedule(extra.kind, extra.payment_month, extra.max_fraction)
    period = request.employment_period
    window = schedule.accrual_window(
        payment_year, None if period is None else period.started_on
    )
    before = previous.get((extra.kind, payment_year))

    def days(stated: tuple[date, ...], run: frozenset[date]) -> frozenset[date]:
        return frozenset(d for d in {*stated, *run} if window.start <= d <= month_end)

    non_accruing = days(
        () if before is None else before.non_accruing_days,
        non_accruing_days(request.events),
    )
    unknown = days(
        () if before is None else before.unknown_days,
        unknown_accrual_days(request.events),
    )
    # An imported window states its ratei up to its day, not the absences
    # behind them: it keeps them, and adds only what the months after it
    # mature, still marked as matured, not counted from days.
    imported = None if before is None or before.days_known else before
    first = window.start if imported is None else imported.through + timedelta(days=1)
    matured = Decimal(0)
    if first <= month_end:
        matured = ExtraMonthAccrual.of(
            schedule,
            payment_year,
            EmploymentPeriod(first, month_end),
            non_accruing_days=non_accruing,
            rule=month_accrual_rule(ctx.contract.ccnl, ctx.worker_category),
            unknown_days=unknown,
            pattern=request.work_pattern,
        ).accrued
    if imported is not None:
        matured += imported.matured
    return ExtraMonthWindow(
        kind=extra.kind,
        payment_year=payment_year,
        through=month_end,
        matured=matured,
        liquidated=Decimal(0) if before is None else before.liquidated,
        non_accruing_days=tuple(sorted(non_accruing)),
        unknown_days=tuple(sorted(unknown)),
        weighted=_weighted(before, matured, ctx),
        days_known=imported is None,
    )


def _weighted(
    before: ExtraMonthWindow | None, matured: Decimal, ctx: RunContext
) -> Decimal | None:
    """Return the hours-weighted ratei after the run.

    Returns:
        The weight recorded before plus the ratei the run matures at its
        part-time ratio; the ratei at that ratio for a new window; ``None``
        when the window before has no weight recorded.
    """
    request = ctx.request
    hours, full = request.weekly_hours, request.full_time_weekly_hours
    ratio = Decimal(1) if hours is None or full is None else hours.value / full.value
    if before is None:
        return matured * ratio
    if before.weighted is None:
        return None
    return min(
        before.weighted + max(matured - before.matured, Decimal(0)) * ratio, matured
    )
