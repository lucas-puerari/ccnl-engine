"""The extra-month windows a run leaves in the state.

A regular or termination run records, per extra month, the window its
month falls in: the ratei matured by the month end (the CCNL month rule)
and the days that accrue nothing, of the state and of the run.  A window
leaves the state when an extra-month run or a termination pays it.
"""

from __future__ import annotations

import calendar
from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.calendar.services import standard_calendar
from italian_payroll_engine.employment.change.services import stretch_ratio
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.leave_share.rules import (
    leave_share,
    maternity_share,
    with_leave_share,
)
from italian_payroll_engine.extra_month.liquidation.weight.rules import run_ratio
from italian_payroll_engine.extra_month.parental.services import own_days as _own
from italian_payroll_engine.extra_month.qualification.services import (
    month_accrual_rule,
    run_non_accruing_days,
    unknown_accrual_days,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.weight.rules import window_weight
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.employment.fact.inputs import WeeklyHours
    from italian_payroll_engine.extra_month.schedule.models import ExtraMonthSchedule
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["calendar_extras", "month_window", "run_windows"]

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
        return _after_payment(ctx, windows)
    if run.run_kind not in _PAYING:
        return None
    month_end = date(run.year, run.month, calendar.monthrange(run.year, run.month)[1])
    period = request.employment_period
    ended_on = None if period is None else period.ended_on
    if ended_on is not None and ended_on <= month_end:
        return ()
    paid = {(r.kind.value, r.year) for r in accrual.competence_runs if r.kind in _EXTRA}
    previous = {(w.kind, w.payment_year): w for w in windows}
    extras = calendar_extras(ctx, run.year)
    current = (month_window(ctx, extra, month_end, previous) for extra in extras)
    for window in current:
        previous[window.kind, window.payment_year] = window
    return tuple(
        w
        for w in sorted(previous.values(), key=lambda w: (w.payment_year, w.kind.value))
        if _keep_window(w, month_end, paid)
    )


def _keep_window(
    window: ExtraMonthWindow, month_end: date, paid: set[tuple[str, int]]
) -> bool:
    """Check whether an accrual window still needs to be carried forward.

    Returns:
        Whether payment and any later reconciliation are still pending.
    """
    if window.advance is not None:
        return month_end < date(window.payment_year, 12, 31)
    return (window.kind.value, window.payment_year) not in paid


def _after_payment(
    ctx: RunContext, windows: tuple[ExtraMonthWindow, ...]
) -> tuple[ExtraMonthWindow, ...]:
    """Close a paid window or record its advance without maturing future ratei.

    Returns:
        The surviving windows, with the amount paid against an advance window.
    """
    year, kind = ctx.payment.run_id.year, ctx.payment.run_id.kind.value
    remaining = tuple(
        w for w in windows if (w.kind.value, w.payment_year) != (kind, year)
    )
    clause = ctx.contract.ccnl.parameters.fourteenth_accrual
    if (
        kind != ExtraMonthKind.FOURTEENTH.value
        or clause is None
        or clause.advance_payment_month is None
    ):
        return remaining
    extra = next((s for s in calendar_extras(ctx, year) if s.kind.value == kind), None)
    accrual = ctx.accrual
    if extra is None or not extra.advances or accrual is None:
        return remaining
    before = next((w for w in windows if w not in remaining), None)
    if before is None:
        before = ExtraMonthWindow(
            extra.kind,
            year,
            accrual.window.nominal_start,
            Decimal(0),
            weighted=Decimal(0),
        )
    weighted = accrual.accrued * accrual.scale * run_ratio(ctx.request)
    return tuple(
        sorted(
            (
                *remaining,
                replace(before, advance=(weighted, ctx.monthly_gross, ctx.tfr_pay)),
            ),
            key=lambda w: (w.payment_year, w.kind.value),
        )
    )


def calendar_extras(ctx: RunContext, year: int) -> tuple[ExtraMonthSchedule, ...]:
    """Return the extra months the run's windows follow.

    Returns:
        Those of the year plan's calendar, an override's payment months
        included; else those of the CCNL standard calendar.
    """
    plan = ctx.request.plan_accrual_days
    if plan is not None and plan.extra_months:
        return plan.extra_months
    return standard_calendar(
        ctx.contract.ccnl,
        year,
        ctx.contract.tctx.competence,
        ctx.request.employment_period,
    ).extra_months


def month_window(
    ctx: RunContext,
    extra: ExtraMonthSchedule,
    month_end: date,
    previous: dict[tuple[ExtraMonthKind, int], ExtraMonthWindow],
) -> ExtraMonthWindow:
    """Return the window of ``extra`` the month of the run falls in.

    The payslip prints its ratei maturati from it
    (:mod:`~italian_payroll_engine.extra_month.progress.services`).

    Returns:
        The ratei matured by ``month_end`` with the days of the window that
        accrue nothing: the state's, the run's and, in a year plan, those
        the plan states on its other runs.
    """
    request, ccnl, events = ctx.request, ctx.contract.ccnl, ctx.request.events
    payment_year = extra.payment_year_for(month_end)
    period = request.employment_period
    window = extra.accrual_window(
        payment_year, None if period is None else period.started_on
    )
    before = previous.get((extra.kind, payment_year))

    def days(stated: tuple[date, ...], run: frozenset[date]) -> frozenset[date]:
        return frozenset(d for d in {*stated, *run} if window.start <= d <= month_end)

    plan, none = request.plan_accrual_days, frozenset[date]()
    non_accruing = days(
        () if before is None else before.non_accruing_days,
        run_non_accruing_days(request, ccnl) | (plan.non_accruing if plan else none),
    )
    own = days(before.kind_non_accruing_days if before else (), _own(ctx, extra))
    unknown = days(
        () if before is None else before.unknown_days,
        unknown_accrual_days(events, ccnl, request) | (plan.unknown if plan else none),
    )
    # An imported window states its ratei up to its day, not the absences
    # behind them: it keeps them, and adds only what the months after it
    # mature, still marked as matured, not counted from days.
    imported = None if before is None or before.days_known else before
    first = window.start if imported is None else imported.through + timedelta(days=1)
    matured = Decimal(0)
    if first <= month_end:
        matured = ExtraMonthAccrual.of(
            extra,
            payment_year,
            EmploymentPeriod(first, month_end),
            non_accruing_days=non_accruing | own,
            rule=month_accrual_rule(ccnl, ctx.worker_category),
            unknown_days=unknown,
            pattern=request.work_pattern,
        ).accrued
    if imported is not None:
        matured += imported.matured
    leave = _leave_factor(ctx, (extra, payment_year), month_end, non_accruing)
    opening = _first_ratio(ctx, (extra, payment_year), month_end)
    return ExtraMonthWindow(
        kind=extra.kind,
        payment_year=payment_year,
        through=month_end,
        matured=matured,
        liquidated=Decimal(0) if before is None else before.liquidated,
        liquidated_weighted=None if before is None else before.liquidated_weighted,
        non_accruing_days=tuple(sorted(non_accruing)),
        unknown_days=tuple(sorted(unknown)),
        kind_non_accruing_days=tuple(sorted(own)),
        weighted=_weighted(before, matured, ctx, (leave, opening)),
        unweighted=Decimal(0) if before is None else before.unweighted,
        days_known=imported is None,
        advance=None if before is None else before.advance,
    )


def _leave_factor(
    ctx: RunContext,
    schedule: tuple[ExtraMonthSchedule, int],
    month_end: date,
    non_accruing: frozenset[date],
) -> Decimal:
    """Return the share of its rateo the month of the run is paid at.

    Returns:
        The share a CCNL pays of a month the compulsory maternity leave
        alone makes accrue (ANASTE: 20%), as the plan weighs it month by
        month; ``1`` without such a leave.
    """
    request = ctx.request
    leave = leave_share(maternity_share(ctx.contract.ccnl), request.events)
    first = date(month_end.year, month_end.month, 1)
    period = request.employment_period
    first = first if period is None else max(first, period.started_on)
    if leave is None or first > month_end:
        return Decimal(1)
    extra, payment_year = schedule
    month = ExtraMonthAccrual.of(
        extra,
        payment_year,
        EmploymentPeriod(first, month_end),
        non_accruing_days=non_accruing,
        rule=month_accrual_rule(ctx.contract.ccnl, ctx.worker_category),
        pattern=request.work_pattern,
    )
    return with_leave_share(month, non_accruing, leave, request.work_pattern).scale


def _first_ratio(
    ctx: RunContext, schedule: tuple[ExtraMonthSchedule, int], end: date
) -> Decimal | None:
    """Return the ratio the ratei of a window opened by the run weigh at.

    Returns:
        The average ratio of the window's months up to the run, by their
        ratei, from the plan's hours (also of months it does not compute);
        ``None`` without the plan's hours or a rateo.
    """
    request = ctx.request
    plan = request.plan_accrual_days
    period = request.employment_period
    if plan is None or not plan.hours or period is None:
        return None
    extra, payment_year = schedule
    rule = month_accrual_rule(ctx.contract.ccnl, ctx.worker_category)
    if period.ended_on is not None:
        end = min(end, period.ended_on)

    def accrual_of(outside: frozenset[date]) -> ExtraMonthAccrual:
        return ExtraMonthAccrual.of(
            extra,
            payment_year,
            EmploymentPeriod(period.started_on, end),
            non_accruing_days=plan.non_accruing | outside,
            rule=rule,
            unknown_days=plan.unknown,
            pattern=request.work_pattern,
        )

    weight = window_weight(accrual_of, plan.hours)
    return weight.weighted / weight.accrued if weight.accrued else None


def _weighted(
    before: ExtraMonthWindow | None,
    matured: Decimal,
    ctx: RunContext,
    factors: tuple[Decimal, Decimal | None],
) -> Decimal | None:
    """Return the hours-weighted ratei after the run.

    Returns:
        The weight before plus the ratei the run matures at its ratio (by
        stretch for a split month) times the leave share; for a new window
        at the plan's ratio, else the run's; ``None`` without a weight.
    """
    leave, first = factors
    ratio = _month_ratio(ctx) * leave
    if before is None:
        return matured * (ratio if first is None else first * leave)
    if before.weighted is None:
        return None
    return min(
        before.weighted + max(matured - before.matured, Decimal(0)) * ratio,
        matured - before.unweighted,
    )


def _month_ratio(ctx: RunContext) -> Decimal:
    """Return the part-time ratio the month of the run accrues at.

    Returns:
        The ratio of the run's hours; for a month paid by stretches, the
        ratio of each stretch over its employed days
        (:func:`~italian_payroll_engine.employment.change.services.stretch_ratio`).
    """
    request = ctx.request
    full = request.full_time_weekly_hours

    def ratio(hours: WeeklyHours | None) -> Decimal:
        return Decimal(1) if hours is None or full is None else hours.value / full.value

    if not request.month_segments:
        return ratio(request.weekly_hours)
    stretches = tuple(
        (s.starts_on, ratio(s.weekly_hours)) for s in request.month_segments
    )
    first = stretches[0][0]
    last = first.replace(day=calendar.monthrange(first.year, first.month)[1])
    period = request.employment_period
    span = None if period is None else period.span_in_month(first.year, first.month)
    if span is not None:
        first, last = span
    return stretch_ratio(stretches, first, last)
