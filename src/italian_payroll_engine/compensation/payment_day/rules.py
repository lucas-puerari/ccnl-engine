"""The day the pay of an extra month is read on.

Multiservizi art. 21: "L'impresa corrisponderà entro il 15 luglio una 14° mensilità
pari a una retribuzione globale mensile", for July to June.  The clause names no
day of that pay, so it is the one in force when it is paid, a rise of 1 July in it.

A clause that names the month of the pay (``extra_month_pay``) is followed
whenever the extra month is paid: the tables and the steps as the ordinary pay of
that month reads them, on its first day, the level and the hours of its last.
"""

from __future__ import annotations

import calendar
from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.run.types import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.payment_day.models import ExtraMonthPay
    from italian_payroll_engine.employment.context.models import TemporalContext
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.run.models import PayrollRun

__all__ = ["pay_until", "service_pay_date", "with_pay_day"]


def pay_until(
    rules: tuple[ExtraMonthPay, ...],
    run: PayrollRun | None,
    period: EmploymentPeriod | None,
) -> date | None:
    """Return the last day of the month whose pay an extra-month run is.

    Returns:
        ``None`` for another run, an extra month no clause ties to a month and
        a worker hired after that month, who had no pay in it.
    """
    rule = next((r for r in rules if run is not None and r.kind == run.run_kind), None)
    if rule is None or run is None:
        return None
    year = run.year if rule.month <= run.month else run.year - 1
    last = date(year, rule.month, calendar.monthrange(year, rule.month)[1])
    return None if period is not None and period.started_on > last else last


def service_pay_date(pay: date, ccnl: CCNL, period: EmploymentPeriod | None) -> date:
    """Keep wage table dates separate from the late hire's personal service.

    Returns:
        The wage date, but not before the hire for a calendar-year advance.
    """
    clause = ccnl.parameters.fourteenth_accrual
    if period is None or clause is None or clause.advance_payment_month is None:
        return pay
    return max(pay, period.started_on)


def with_pay_day(
    tctx: TemporalContext,
    ccnl: CCNL,
    run: PayrollRun | None,
    period: EmploymentPeriod | None = None,
) -> TemporalContext:
    """Return ``tctx`` with the day the pay of the run is read on.

    Returns:
        ``tctx`` with ``pay_from`` for a quattordicesima whose clause states
        the month of its pay (``AccrualYear.pay_month``), paid from the first
        day of that month on, or for an extra month that is the pay of a
        month (:func:`pay_until`); ``tctx`` itself for every other run.
    """
    until = pay_until(ccnl.parameters.extra_month_pay, run, period)
    if until is not None:
        return replace(tctx, pay_from=until.replace(day=1))
    clause = ccnl.parameters.fourteenth_accrual
    if clause is None or clause.pay_month is None or run is None:
        return tctx
    day = date(run.year, clause.pay_month, 1)
    if run.run_kind is not RunKind.FOURTEENTH or tctx.payment < day:
        return tctx
    return replace(tctx, pay_from=day)
