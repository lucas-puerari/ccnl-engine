"""The absences without pay of the month of a run."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.compensation.entry.absences.rules import daily_hours
from italian_payroll_engine.leave.accrual.absence.rules import (
    unpaid_absences,
    working_days,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.leave.accrual.absence.rules import MonthAbsences
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["month_absences"]

_WEEK_DAYS = 5


def month_absences(ctx: RunContext, suspended: frozenset[date]) -> MonthAbsences:
    """Return the working days of the run's month absent without pay.

    An absence of a reason the CCNL pays in part keeps a right to the pay:
    it is not counted.

    Returns:
        The absences of the run and the days of the leaves in ``suspended``.
    """
    request, ccnl = ctx.request, ctx.contract.ccnl
    month = ctx.contract.tctx.competence
    holidays = ctx.repo.load_national_holidays().in_year(month.year)
    work = ccnl.work_rules
    rules = None if work is None else work.absence_rules
    paid = set() if rules is None else {r.reason for r in rules.reasons if r.shares}
    return unpaid_absences(
        working_days(month, request.full_time_week_days or _WEEK_DAYS, holidays),
        [
            event
            for event in request.events
            if isinstance(event, AbsenceEvent) and event.reason not in paid
        ],
        suspended,
        daily_hours(request, ccnl, ctx.contract.level, month.replace(day=1)),
    )
