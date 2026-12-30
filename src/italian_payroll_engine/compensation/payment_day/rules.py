"""The day the pay of the quattordicesima is read on.

Multiservizi art. 21: "L'impresa corrisponderà entro il 15 luglio una 14° mensilità
pari a una retribuzione globale mensile", for July to June.  The clause names no
day of that pay, so it is the one in force when it is paid, a rise of 1 July in it.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.run.types import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.context.models import TemporalContext
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.run.models import PayrollRun

__all__ = ["service_pay_date", "with_pay_day"]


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
    tctx: TemporalContext, ccnl: CCNL, run: PayrollRun | None
) -> TemporalContext:
    """Return ``tctx`` with the day the pay of the run is read on.

    Returns:
        ``tctx`` with ``pay_from`` for a quattordicesima whose clause states
        the month of its pay (``AccrualYear.pay_month``), paid from the first
        day of that month on; ``tctx`` itself for every other run.
    """
    clause = ccnl.parameters.fourteenth_accrual
    if clause is None or clause.pay_month is None or run is None:
        return tctx
    day = date(run.year, clause.pay_month, 1)
    if run.run_kind is not RunKind.FOURTEENTH or tctx.payment < day:
        return tctx
    return replace(tctx, pay_from=day)
