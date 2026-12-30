"""The day an extra month is paid, one rule for every entry point.

The CCNL day of the clause (``parameters.thirteenth_payment_day`` or
``fourteenth_payment_day``, e.g. 24 December and 1 July for the CCNL
Terziario art. 220 and 221) when it fixes one; otherwise the extra month is
paid with the payslips of its month, on their day.  The year plan, the
payslip computed on its own and the withholding projection all read this
date, so a termination before it is closed the same way by each of them.

The run of the quattordicesima belongs to the last month the clause accrues it
over (``parameters.fourteenth_accrual``), whatever the day it is paid on.
"""

from __future__ import annotations

import calendar
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.probation.rules import probation_exit_exclusion
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.calendar.models import WorkCalendar
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.extra_month.models import MonthAccrualRule
    from italian_payroll_engine.extra_month.schedule.models import ExtraMonthSchedule

__all__ = ["check_accrual_month", "due_at_the_end", "extra_payment_date"]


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
    accrual = ccnl.parameters.fourteenth_accrual
    if (
        kind == "fourteenth"
        and accrual is not None
        and (
            accrual.advance_payment_month is not None
            and payment_month != accrual.advance_payment_month
        )
    ):
        clause = None
    if clause is None or clause.day is None:
        month = payment_month if clause is None else clause.month
        last = calendar.monthrange(year, month)[1]
        return date(year, month, min(day, last))
    return date(year, clause.month, clause.day)


def settlement_payment_date(ccnl: CCNL, kind: str, month: int, paid_on: date) -> date:
    """Use a contractual service cutoff when deciding whether final pay settles.

    Returns:
        The payment date, or the end of the advance month when service until
        then is required and the ordinary pay was scheduled earlier.
    """
    clause = ccnl.parameters.fourteenth_accrual
    if kind != "fourteenth" or clause is None or not clause.advance_requires_month_end:
        return paid_on
    if month != clause.advance_payment_month:
        return paid_on
    year = paid_on.year
    return max(paid_on, date(year, month, calendar.monthrange(year, month)[1]))


def check_accrual_month(
    ccnl: CCNL, kind: ExtraMonthKind, year: int, month: int, *, field: str
) -> None:
    """Refuse a quattordicesima run of a month that does not end its accrual.

    The engine counts the twelve months that end with the month of the run
    and reads the pay of that month: a run of July would count August to
    July for a clause that says "dal 1° luglio al 30 giugno".

    Args:
        ccnl: The contract, whose clause may name the twelve months.
        kind: The extra month of the run.
        year: Year of the run.
        month: Month of the run.
        field: Input that states the month, named by the error.

    Raises:
        InvalidInputError: When the clause names other twelve months.
    """
    clause = ccnl.parameters.fourteenth_accrual
    if (
        clause is None
        or kind is not ExtraMonthKind.FOURTEENTH
        or month in {clause.last_month, clause.advance_payment_month}
    ):
        return
    msg = (
        f"the CCNL {ccnl.meta.ccnl_id} accrues the quattordicesima over the "
        f"twelve months that end in month {clause.last_month}, not {month}: its "
        f"run is PayrollRun.fourteenth({year}, {clause.last_month}), whatever "
        f"the day it is paid on. A plan moves that day with "
        f"CompetenceYearPlan.payment_dates, a single run with its payment_date"
    )
    raise InvalidInputError(msg, field=field, feature="extra_month")


def due_at_the_end(
    calendar: WorkCalendar,
    period: EmploymentPeriod,
    rule: MonthAccrualRule,
) -> tuple[ExtraMonthSchedule, ...]:
    """Return the extra months eligible for settlement at the end.

    Returns:
        Those of the calendar, less any installments excluded on probation exit.
    """
    clause = probation_exit_exclusion(rule.probation_exit, period)
    excluded = frozenset() if clause is None else clause.kinds
    return tuple(extra for extra in calendar.extra_months if extra.kind not in excluded)
