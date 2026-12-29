"""A holiday on a Sunday worked, in a sickness or a work injury.

For a worker who rests on another day a Sunday is a working day: a holiday on
it, in a sickness or an injury, takes the holiday clause of the absence
(Turismo art. 127 c. 4: "una giornata di retribuzione contrattuale" to "tutto il
personale assente nelle giornate di festività, per riposo settimanale, per
malattia, infortunio").  A Sunday the holiday quota pays on its own (L.
260/1949 art. 5 c. 3, or the clause of the CCNL) stays an ordinary day of the
absence: the quota is on top of it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.compensation.sunday_holiday.rest import RestDays
from ccnl_engine.compensation.sunday_holiday.rules import (
    STATUTORY,
    clause_of,
    sundays,
)
from ccnl_engine.sickness.holiday.rules import sunday_target_holidays

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.sickness.holiday.models import SicknessHoliday

__all__ = ["worked_sundays"]


def _paid_apart(ctx: RunContext) -> frozenset[date]:
    """Return the Sundays of the month the holiday quota pays on their own.

    Returns:
        The statutory ones, or those the clause of the CCNL lists.
    """
    clause = clause_of(ctx)
    return frozenset(
        day
        for code, day in sundays(ctx)
        if code in (STATUTORY if clause is None else clause.holidays_on(day))
    )


def worked_sundays(ctx: RunContext, target: SicknessHoliday | None) -> frozenset[date]:
    """Return the holidays on a Sunday the clause ``target`` of an absence pays.

    Returns:
        Those the holiday quota does not pay on its own, for a worker who
        rests on another day than Sunday; else none.
    """
    found = sunday_target_holidays(
        target,
        ctx.repo.load_national_holidays(),
        ctx.request.period_id.year,
        ctx.request.employer,
    )
    rest = RestDays(
        ctx.request.weekly_rest_day.number,
        getattr(ctx.request, "weekly_rest_days", None),
    )
    return frozenset(day for day in found if not rest.falls_on(day)) - _paid_apart(ctx)
