"""The weekdays on which a waiting day takes nothing off the pay.

A day without work due has no pay to lose.  The first three days of an illness
have no INPS indemnity, and a CCNL may leave them unpaid or pay a part of them
(FIPE art. 190 c. 3: whole only past five days of illness).  Of a vertical part
time only those agreed as days of work are taken off, each at the quota of the
CCNL, and paid back at its rate.

The days INPS pays are left alone.  INPS counts six days a week for the operai
and seven for the impiegati "anche se nell'arco della settimana siano previste
giornate di totale inattivita'", a case "equiparabile [...] al part time
orizzontale" (circular 182 of 4 August 1997, par. 1): the deduction of a day off
and its indemnity stand together.

READING: circular 41 of 13 March 2006, par. 6-2, on the part time "verticale e
misto", pays "in misura ridotta" an illness that starts in a pause.  It does not
name the week, nor the circular of 1997: an illness that starts on a day off of
the week keeps the whole INPS rate here.

Fewer days than the full-time week make a vertical part time.  The week of a
full time or of a horizontal part time has no day off here: the sixth day of a
quota over 26 is a day of that quota by the convention of the CCNL, worked or
not, for every worker of the full-time week.

A quota over 30 counts the days of the calendar, worked or not, and stays as it
is (domestic work: "giorni di calendario", with sickness as the example).  So
does a worker paid by the hour, from whom no sick day is taken off.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.employment.full_time.rules import is_vertical

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.sickness.term.rules import DailyQuota

__all__ = ["with_days_off"]


def with_days_off(quota: DailyQuota | None, ctx: RunContext) -> DailyQuota | None:
    """Return ``quota`` with the weekdays a vertical part time does not work.

    Returns:
        The quota with each ``date.weekday()`` without hours in
        ``Employment.work_pattern``; unchanged without a vertical pattern of
        the week, for a quota of calendar days and for a worker paid by the
        hour.
    """
    pattern = ctx.request.work_pattern
    hours = None if pattern is None else pattern.weekday_hours
    if (
        quota is None
        or hours is None
        or quota.method is DailyDivisorMethod.BY_30
        or ctx.proration.hourly is not None
        or not is_vertical(pattern, ctx.request.full_time_week_days)
    ):
        return quota
    return replace(quota, days_off=frozenset(n for n in range(7) if not hours[n]))
