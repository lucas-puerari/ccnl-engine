"""Date the award year a worker takes with the last pay."""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

__all__ = ["leaver_year"]


def leaver_year(
    period: EmploymentPeriod, ended_on: date, pay_month: int
) -> tuple[date, int]:
    """Return the employed part of the award year due at the exit.

    It is the year running on ``ended_on`` or, in the month that pays the
    award, the year that ended the day before that month.

    Args:
        period: The employment, for its first day.
        ended_on: Its last day.
        pay_month: Month that pays the award, the first of a new award year.

    Returns:
        The first day counted, of the award year or of a later hire, and the
        calendar days from it to the last one, both included; no days for a
        worker hired in the month that pays the award.
    """
    last = ended_on
    if ended_on.month == pay_month:
        last = ended_on.replace(day=1) - timedelta(days=1)
    year = last.year if last.month >= pay_month else last.year - 1
    first = max(date(year, pay_month, 1), period.started_on)
    return first, max(0, (last - first).days + 1)
