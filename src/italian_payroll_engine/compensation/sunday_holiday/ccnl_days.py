"""Days of a CCNL clause outside the national calendar: CCNL and half days.

Marittimi, Sezione 15, art. 12: 16 August is a holiday of the CCNL (letter
c) and Good Friday, 2 November, 24 and 31 December are semifestive days,
whose Sunday (or Saturday on a five-day week) owes half a daily quota.
Multiservizi art. 41 pays the four religious holidays of L. 54/1977 art. 1
that fall on the weekly rest day: 19 March, the Ascension, Corpus Domini and
29 June.
"""

from __future__ import annotations

import datetime as dt
from typing import TYPE_CHECKING

from italian_payroll_engine.calendar.holiday.models import easter_sunday
from italian_payroll_engine.compensation.sunday_holiday.rules import employed, rest_day

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.sunday_holiday.models import (
        SundayHolidayPay,
    )
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["ASCENSION", "CORPUS_DOMINI", "GOOD_FRIDAY", "clause_days", "day_of"]

#: Code of Good Friday, two days before Easter Sunday.
GOOD_FRIDAY = "good_friday"
#: Code of the Ascension, on the Thursday 39 days after Easter Sunday.
ASCENSION = "ascension"
#: Code of Corpus Domini, on the Thursday 60 days after Easter Sunday.
CORPUS_DOMINI = "corpus_domini"
_FROM_EASTER = {GOOD_FRIDAY: -2, ASCENSION: 39, CORPUS_DOMINI: 60}
_SATURDAY = 5


def day_of(code: str, year: int) -> dt.date:
    """Return the date of the day ``code`` in ``year``.

    Returns:
        A day counted from Easter, or the ``MM-DD`` of the code.
    """
    if code in _FROM_EASTER:
        return easter_sunday(year) + dt.timedelta(days=_FROM_EASTER[code])
    month, day = (int(part) for part in code.split("-"))
    return dt.date(year, month, day)


def clause_days(
    ctx: RunContext, clause: SundayHolidayPay | None, codes: tuple[str, ...]
) -> list[dt.date]:
    """Return the days of ``codes`` the clause pays in the month of the run.

    Returns:
        The days on the weekday the clause pays (Sunday, or the rest day),
        or on a Saturday for a clause that pays it, within the employment.
    """
    if clause is None or not codes:
        return []
    year, month = ctx.request.period_id.year, ctx.request.period_id.month
    rest = rest_day(ctx, clause)
    days = (day_of(code, year) for code in codes)
    return sorted(
        day
        for day in days
        if day.month == month
        and (rest.falls_on(day) or (clause.on_saturday and day.weekday() == _SATURDAY))
        and employed(ctx, day)
    )
