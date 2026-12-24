"""The day an extra month is paid, one rule for every entry point.

The CCNL day of the clause (``parameters.thirteenth_payment_day`` or
``fourteenth_payment_day``, e.g. 24 December and 1 July for the CCNL
Terziario art. 220 and 221) when it fixes one; otherwise the extra month is
paid with the payslips of its month, on their day.  The year plan, the
payslip computed on its own and the withholding projection all read this
date, so a termination before it is closed the same way by each of them.
"""

from __future__ import annotations

import calendar
from datetime import date
from typing import TYPE_CHECKING

from ccnl_engine.extra_month.schedule.models import ExtraMonthKind

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.calendar.models import WorkCalendar
    from ccnl_engine.employment.period.inputs import EmploymentPeriod
    from ccnl_engine.extra_month.models import MonthAccrualRule
    from ccnl_engine.extra_month.schedule.models import ExtraMonthSchedule

__all__ = ["due_at_the_end", "extra_payment_date"]


def extra_payment_date(
    ccnl: CCNL, kind: str, year: int, payment_month: int, day: int
) -> date:
    """Return the day the extra month ``kind`` of ``payment_month`` is paid.

    Args:
        ccnl: The contract, whose clause may fix the day.
        kind: ``"thirteenth"`` or ``"fourteenth"``.
        year: Year of the payment month.
        payment_month: Month of the extra-month run.
        day: Day the payslips of the month are paid on, without a clause.

    Returns:
        The day of the clause, else ``day`` of the month of the clause (with
        the ordinary pay of that month) or of ``payment_month``, the last
        day of the month when it has no such day.
    """
    clause = {
        "thirteenth": ccnl.parameters.thirteenth_payment_day,
        "fourteenth": ccnl.parameters.fourteenth_payment_day,
    }.get(kind)
    if clause is None or clause.day is None:
        month = payment_month if clause is None else clause.month
        last = calendar.monthrange(year, month)[1]
        return date(year, month, min(day, last))
    return date(year, clause.month, clause.day)


def due_at_the_end(
    calendar: WorkCalendar,
    period: EmploymentPeriod,
    ended_on: date,
    rule: MonthAccrualRule,
) -> tuple[ExtraMonthSchedule, ...]:
    """Return the extra months an end on ``ended_on`` pays the ratei of.

    Returns:
        Those of the calendar, without the quattordicesima for an end in the
        probation when ``rule`` gives it only after.
    """
    until = period.probation_until
    if not rule.fourteenth_after_probation or until is None or ended_on > until:
        return calendar.extra_months
    return tuple(
        extra
        for extra in calendar.extra_months
        if extra.kind is not ExtraMonthKind.FOURTEENTH
    )
