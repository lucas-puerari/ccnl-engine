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
    from ccnl_engine.compensation.models import Level
    from ccnl_engine.employment.context.models import TemporalContext
    from ccnl_engine.employment.period.inputs import EmploymentPeriod

__all__ = ["from_the_hire_day"]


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
    first = tctx.competence
    if period is None or not first < period.started_on:
        return tctx
    hired = period.started_on
    if (hired.year, hired.month) != (first.year, first.month):
        return tctx
    salary = level.base_salary
    if salary.period_at(first) is not None or salary.period_at(hired) is None:
        return tctx
    return replace(tctx, competence=hired)
