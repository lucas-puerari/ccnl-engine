"""The holidays of a maternity leave or an injury the CCNL tops up."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.sickness.holiday.category.rules import (
    holiday_category_issue,
)
from italian_payroll_engine.sickness.holiday.rules import covered_target_holidays

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.injury.models import InjuryRules
    from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.employer.inputs import EmployerProfile
    from italian_payroll_engine.employment.category.models import WorkerCategory

__all__ = ["injury_holidays", "leave_holidays"]


def leave_holidays(
    rules: MaternityRules | None,
    span: tuple[date, date],
    employer: EmployerProfile | None,
    category: WorkerCategory | None,
) -> tuple[frozenset[date], tuple[CalculationIssue, ...]]:
    """Return the holidays of the leave the CCNL tops up, and what it asks.

    Returns:
        The covered days of ``span``, none for a category the clause leaves
        out; when it goes by a category that is not known, no day and an
        issue naming it, if a covered day falls in the leave.
    """
    target = None if rules is None else rules.holiday
    covered = None if target is None else target.covers(category)
    if target is None or covered is False:
        return frozenset(), ()
    days = target.holidays(
        *span, None if employer is None else employer.patron_saint_day
    )
    if covered:
        return days, ()
    issue = holiday_category_issue("maternity_leave", days)
    return frozenset(), () if issue is None else (issue,)


def injury_holidays(
    rules: InjuryRules | None,
    span: tuple[date, date],
    waiting_end: date,
    employer: EmployerProfile | None,
    category: WorkerCategory | None,
    sundays: frozenset[date] = frozenset(),
) -> tuple[frozenset[date], tuple[CalculationIssue, ...]]:
    """Return the holidays of an injury the CCNL tops up, and its question.

    Args:
        rules: What the CCNL adds to the pay of the injury.
        span: Days of the injury in the run.
        waiting_end: Last day INAIL does not pay.
        employer: The employer, for its patron saint's day.
        category: The category of the worker, ``None`` when unknown.
        sundays: Holidays on a Sunday of a worker who rests on another day.

    Returns:
        The days :func:`leave_holidays` returns, of the target of ``rules``; a
        day the waiting period already pays at the target raises no issue.
    """
    if rules is None or rules.holiday is None:
        return frozenset(), ()
    target = rules.holiday
    covered = target.covers(category)
    if covered is False:
        return frozenset(), ()
    days = covered_target_holidays(
        target, load_national_holidays(), span[0].year, employer
    )
    days |= sundays
    if covered:
        return days, ()
    whole = (rules.carenza_rate or 0) >= target.rate
    found = (
        day
        for day in days
        if span[0] <= day <= span[1] and not (whole and day <= waiting_end)
    )
    issue = holiday_category_issue("workplace_injury", found)
    return frozenset(), () if issue is None else (issue,)
