"""The day a first, partial month reads the CCNL tables at.

A run reads the minimo and the other tables of the CCNL on the first day of
its month.  A level whose table starts inside the month (the Tecnologi of
the Università, from 25 February 2026) has none on that day; a worker hired
on or after the start of the table is paid only for the days from the hire,
all under that table, so the run reads the tables on the hire day.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.context.models import TemporalContext
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

__all__ = ["from_the_hire_day", "reading_day"]


def from_the_hire_day(
    tctx: TemporalContext, level: Level, period: EmploymentPeriod | None
) -> TemporalContext:
    """Return ``tctx`` read on the hire day when the month has no minimo.

    Returns:
        ``tctx`` with ``competence`` set to the hire day when the employment
        starts inside the month, the level has no minimo on the first day of
        the month and has one on the hire day; ``tctx`` otherwise, so a month
        without any table keeps its missing-rule error.
    """
    day = reading_day(tctx.competence, level, period)
    return tctx if day == tctx.competence else replace(tctx, competence=day)


def reading_day(first: date, level: Level, period: EmploymentPeriod | None) -> date:
    """Return the day the run of the month of ``first`` reads the tables at.

    The year plans check the tables of each run on this same day before
    computing it.

    Returns:
        The hire day when the employment starts inside the month, the level
        has no minimo on ``first`` and has one on the hire day; ``first``
        otherwise.
    """
    if period is None or not first < period.started_on:
        return first
    hired = period.started_on
    if (hired.year, hired.month) != (first.year, first.month):
        return first
    salary = level.base_salary
    if salary.period_at(first) is not None or salary.period_at(hired) is None:
        return first
    return hired
