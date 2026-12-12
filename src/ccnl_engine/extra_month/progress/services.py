"""Ratei of the extra months accrued by the end of a run's month.

A payslip prints the ratei maturati of the tredicesima and quattordicesima:
the months of the current accrual window the employment has accrued by the
end of the month of the run, counted by the CCNL month rule as the
extra-month run would count them
(:func:`~ccnl_engine.extra_month.services.run_accrual`).
The count is the window the run leaves in the state
(:func:`~ccnl_engine.extra_month.balance.services.month_window`), read
before a payment or the termination takes it out: the absences of the run,
of the earlier runs the state records and, in a year plan, of its other
runs suspend accrual as they do for the extra-month run.
"""

from __future__ import annotations

import calendar
from datetime import date
from typing import TYPE_CHECKING

from ccnl_engine.calendar.services import standard_calendar
from ccnl_engine.extra_month.balance.services import month_window
from ccnl_engine.extra_month.progress.models import ExtraMonthProgress
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["run_extra_month_progress"]

_PAYING = frozenset({RunKind.REGULAR, RunKind.TERMINATION})
_MONTHS = 12


def run_extra_month_progress(ctx: RunContext) -> tuple[ExtraMonthProgress, ...]:
    """Return the ratei maturati of each extra month of the CCNL.

    Returns:
        One entry per extra month, in payment order, for a regular or a
        termination run; nothing for any other run.
    """
    request = ctx.request
    run = request.run
    if run is None or run.run_kind not in _PAYING:
        return ()
    ccnl = ctx.contract.ccnl
    year, month = run.year, run.month
    month_end = date(year, month, calendar.monthrange(year, month)[1])
    period = request.employment_period
    if period is not None and period.ended_on is not None:
        month_end = min(month_end, period.ended_on)
    previous = {
        (w.kind, w.payment_year): w
        for w in request.opening_state.accrual.extra_month_windows
    }
    standard = standard_calendar(ccnl, year, ctx.contract.tctx.competence)
    progress = []
    for extra in standard.extra_months:
        window = month_window(ctx, extra, month_end, previous)
        progress.append(
            ExtraMonthProgress(
                kind=extra.kind,
                payment_year=window.payment_year,
                months=window.matured,
                fraction=window.matured / _MONTHS * extra.max_fraction,
            )
        )
    return tuple(progress)
