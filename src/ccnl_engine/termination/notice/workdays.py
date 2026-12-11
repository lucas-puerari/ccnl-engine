"""A notice counted in working days, and the months its indemnity pays.

Acconciatura ed estetica art. 38: "livello 3°: 20 giorni lavorativi".  A
band in working days counts the days the worker works: Monday to Friday
on a five-day week, Monday to Saturday otherwise (the "giorni lavorativi"
of the law, every day but Sunday), national holidays excluded.  The
indemnity of a notice not given is the pay of the period it covers: a band
in working days pays the calendar days of its period, a thirtieth of a
month each; any other band its months and days.
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.termination.notice.absences import suspended
from ccnl_engine.termination.notice.models import NoticeStart
from ccnl_engine.termination.notice.rules import (
    NoticePeriod,
    _first_or_sixteenth,
    next_monday,
    notice_period,
)

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.calendar.holiday.models import NationalHolidays
    from ccnl_engine.termination.notice.models import NoticeBand

__all__ = ["band_months", "period_of"]

_DAY = timedelta(days=1)
_MONTH_DAYS = Decimal(30)


def period_of(
    band: NoticeBand,
    received_on: date,
    starts: NoticeStart,
    week_days: int | None,
    holidays: NationalHolidays | None,
    absences: tuple[tuple[date, date], ...] = (),
) -> NoticePeriod:
    """Return the notice of ``band`` on an act received on ``received_on``.

    Returns:
        :func:`~ccnl_engine.termination.notice.rules.notice_period` for a
        band in calendar time; for one in working days, the period from its
        first day to the day that completes them; either moved past the
        ``absences`` that suspend it (:func:`.absences.suspended`).
    """
    if not band.working_days:
        return suspended(notice_period(band, received_on, starts), absences)
    if starts is NoticeStart.FIRST_OR_SIXTEENTH:
        first = _first_or_sixteenth(received_on)
    elif starts is NoticeStart.SAME_DAY:
        first = received_on
    elif starts is NoticeStart.MONDAY:
        first = next_monday(received_on)
    else:
        first = received_on + _DAY
    weekdays = 5 if week_days == 5 else 6
    day, counted = first - _DAY, 0
    while counted < band.days:
        day += _DAY
        if day.weekday() < weekdays and not (
            holidays is not None and holidays.is_holiday(day)
        ):
            counted += 1
    return suspended(NoticePeriod(first, day, band), absences)


def band_months(band: NoticeBand, period: NoticePeriod) -> Decimal:
    """Return the monthly pays a notice of ``band`` not given is worth.

    Returns:
        ``indemnity_months`` when the band states it; the calendar days of
        ``period`` over thirty for a band in working days; the months and
        days of the band, a day a thirtieth, otherwise.
    """
    if band.indemnity_months is not None:
        return band.indemnity_months
    if band.working_days:
        return Decimal(period.counted) / _MONTH_DAYS
    return Decimal(band.months) + Decimal(band.days) / _MONTH_DAYS
