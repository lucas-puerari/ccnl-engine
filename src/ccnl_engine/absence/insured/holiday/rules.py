"""The holidays of a maternity leave the CCNL tops up for the worker."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.sickness.holiday.category.rules import holiday_category_issue

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.absence.insured.maternity_rules import MaternityRules
    from ccnl_engine.decision.models import CalculationIssue
    from ccnl_engine.employer.inputs import EmployerProfile
    from ccnl_engine.employment.category.models import WorkerCategory

__all__ = ["leave_holidays"]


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
