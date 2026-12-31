"""A notice counted in working days, and the months its indemnity pays.

Acconciatura ed estetica art. 38: "livello 3°: 20 giorni lavorativi".  A
band in working days counts the days the worker works: Monday to Friday
on a five-day week, Monday to Saturday otherwise (the "giorni lavorativi"
of the law, every day but Sunday), national holidays excluded.  The
indemnity of a notice not given is the pay of the period it covers: a band
in working days pays its working days over the working days of a month, 26
on a six-day week and 22 on a five-day one, 26 for a band that counts the
Saturday on any week (``NoticeBand.saturday_counts``) (maintainer decision of 12
December 2026: the same act pays the same amount whatever the weekday it
arrives on); any other band its months and days, a day a thirtieth.
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.termination.notice.absences.rules import suspended
from italian_payroll_engine.termination.notice.rules import (
    NoticePeriod,
    first_day,
    notice_period,
)
from italian_payroll_engine.termination.notice.types import NoticeStart

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.calendar.holiday.models import NationalHolidays
    from italian_payroll_engine.employment.fact.inputs import WorkPattern
    from italian_payroll_engine.termination.notice.band.models import NoticeBand

__all__ = ["band_months", "period_months", "period_of"]

_DAY = timedelta(days=1)
_MONTH_DAYS = Decimal(30)
#: Working days of a month on a six-day and on a five-day week.
_MONTH_WORKING_DAYS = {6: Decimal(26), 5: Decimal(22)}
#: The days of a six-day week over those of a five-day one of equal hours.
_SIX_DAY_RATIO = Decimal("1.2")


def period_of(
    band: NoticeBand,
    received_on: date,
    starts: NoticeStart,
    week_days: int | None,
    holidays: NationalHolidays | None,
    absences: tuple[tuple[date, date], ...] = (),
    *,
    work_pattern: WorkPattern | None = None,
) -> NoticePeriod:
    """Return the notice of ``band`` on an act received on ``received_on``.

    Returns:
        :func:`~italian_payroll_engine.termination.notice.rules.notice_period` for a
        band in calendar time; for one in working days, the period from its
        first day to the day that completes them (a fraction of a day, on
        a five-day week of a six-day band, ends on the day it falls in);
        either moved past the
        ``absences`` that suspend it (:func:`.absences.suspended`).
    """
    if not band.working_days:
        return suspended(
            notice_period(band, received_on, starts, work_pattern=work_pattern),
            absences,
        )
    first = first_day(starts, received_on)
    weekdays = 5 if week_days == 5 and not band.saturday_counts else 6
    target = Decimal(band.days)
    if band.six_day_week and weekdays == 5:
        target /= _SIX_DAY_RATIO
    day, counted = first - _DAY, 0
    while counted < target:
        day += _DAY
        if day.weekday() < weekdays and not (
            holidays is not None and holidays.is_holiday(day)
        ):
            counted += 1
    return suspended(
        NoticePeriod(first, day, band, week_days=weekdays, holidays=holidays),
        absences,
    )


def band_months(band: NoticeBand, week_days: int | None) -> Decimal:
    """Return the monthly pays a notice of ``band`` not given is worth.

    Returns:
        ``indemnity_months`` when the band states it; for a band in working
        days, its days over the working days of a month of the week (22 on
        a five-day week, else 26; 26 on any week for a band in days of a
        six-day week or that counts the Saturday; those the band states); the
        months and days of the band, a day a thirtieth, otherwise.
    """
    if band.indemnity_months is not None:
        return band.indemnity_months
    if band.working_days:
        six = band.six_day_week or band.saturday_counts or week_days != 5
        month = _MONTH_WORKING_DAYS[6 if six else 5]
        if band.month_working_days is not None:
            month = band.month_working_days * (_SIX_DAY_RATIO if six else 1)
        return Decimal(band.days) / month
    return Decimal(band.months) + Decimal(band.days) / _MONTH_DAYS


def period_months(period: NoticePeriod, week_days: int | None) -> Decimal:
    """Return the monthly pays the whole notice of ``period`` is worth.

    Returns:
        The pays of its band (:func:`band_months`) and of the days the CCNL
        adds before the band starts, a day a thirtieth.
    """
    added = Decimal(period.added_days) / _MONTH_DAYS
    return band_months(period.band, week_days) + added
