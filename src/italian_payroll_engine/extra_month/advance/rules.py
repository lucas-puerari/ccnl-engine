"""True-up of an extra month paid before its window closes."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.extra_month.balance.services import (
    calendar_extras,
    month_window,
)
from italian_payroll_engine.extra_month.liquidation.weight.rules import run_ratio
from italian_payroll_engine.extra_month.probation.rules import excludes_ordinary
from italian_payroll_engine.extra_month.qualification.services import (
    worker_probation_exit,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _apply_extra_month_policy
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_ZERO = Decimal(0)


def advance_adjustment(ctx: RunContext) -> tuple[Decimal, Decimal]:
    """Settle a paid advance at the employment or accrual window end.

    Compare weight, not the current wage, so a change of level alone cannot
    reprice instalments already paid. Recover excess at the average rate of
    the advance; if more weight accrued, value only the excess at closing pay.

    Returns:
        The signed gross and TFR amounts of the adjustment.
    """
    run = ctx.request.run
    if run is None or run.run_kind not in {RunKind.REGULAR, RunKind.TERMINATION}:
        return _ZERO, _ZERO
    period = ctx.request.employment_period
    year, month = run.year, run.month
    end = None if period is None else period.ended_on
    if end is None or (end.year, end.month) != (year, month):
        if month != 12:
            return _ZERO, _ZERO
        end = date(year, 12, 31)
    windows = {
        (w.kind, w.payment_year): w
        for w in ctx.opening.accrual.extra_month_windows
        if w.advance is not None
    }
    if not windows:
        return _ZERO, _ZERO
    for extra in calendar_extras(ctx, year):
        previous = windows.get((extra.kind, year))
        if previous is None or previous.advance is None or not extra.advances:
            continue
        actual = month_window(ctx, extra, end, windows)
        paid, gross, tfr = previous.advance
        ratio = run_ratio(ctx.request)
        probation = worker_probation_exit(ctx.request, ctx.contract.ccnl)
        due = (
            _ZERO
            if excludes_ordinary(probation, extra.kind)
            else ((actual.weighted or _ZERO) + actual.unweighted * ratio)
        )
        return advance_difference(
            ctx, extra.kind.value, extra.max_fraction, due, (paid, gross, tfr)
        )
    return _ZERO, _ZERO


def advance_difference(
    ctx: RunContext,
    kind: str,
    fraction: Decimal,
    due: Decimal,
    advance: tuple[Decimal, Decimal, Decimal],
) -> tuple[Decimal, Decimal]:
    """Price the difference between earned and advanced weighted twelfths.

    Returns:
        The signed gross and TFR amounts, each rounded to cents.
    """
    paid, gross, tfr = advance
    delta = due - paid
    if not delta:
        return _ZERO, _ZERO
    if delta < 0:
        return money(gross * delta / paid), money(tfr * delta / paid)
    share = delta * fraction / (Decimal(12) * run_ratio(ctx.request))
    scaled = _apply_extra_month_policy(ctx.ratei_chain, kind, share)
    amount = money(scaled.base + scaled.seniority + scaled.allowances_total)
    return amount, amount - scaled.tfr_excluded_total
