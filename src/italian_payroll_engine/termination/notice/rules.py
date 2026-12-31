"""The notice period of a termination, from the act and the CCNL band."""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date, timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.termination.notice.types import NoticeStart

if TYPE_CHECKING:
    from italian_payroll_engine.calendar.holiday.models import NationalHolidays
    from italian_payroll_engine.employment.fact.inputs import WorkPattern
    from italian_payroll_engine.termination.notice.band.models import NoticeBand

__all__ = [
    "NoticePeriod",
    "add_months",
    "first_day",
    "half_or_end",
    "next_monday",
    "notice_period",
]

_DAY = timedelta(days=1)


def add_months(day: date, months: int) -> date:
    """Return ``day`` moved by ``months``, on the last day of a shorter month.

    Returns:
        The same day of the month ``months`` later, or the month's last day.
    """
    year, month = divmod(day.month - 1 + months, 12)
    year, month = day.year + year, month + 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


@dataclass(frozen=True)
class NoticePeriod:
    """The notice an act of termination opens.

    Attributes:
        first_day: First day of notice, the day after the act is received.
        last_day: Last day of notice.
        band: The CCNL band it comes from.
        absent_days: Days of documented absence within it, which the notice
            does not count (:mod:`.absences`).
        week_days: Working days of the week of a band in working days (5 or
            6), ``None`` for a band in calendar time: the days the notice
            counts, and pays in proportion, are then the working ones.
        holidays: National holidays, which a band in working days skips.
        absences: The documented absences the notice is moved past.
        added_days: Days before the start of the band that the CCNL adds to
            the notice (:attr:`.NoticeStart.FIRST_OR_SIXTEENTH_WITH_GAP`).
        ends_by: Last day the notice may be owed for, the term of a
            fixed-term contract (:attr:`.FixedTermResignation.within_term`);
            ``None`` without a limit.  The days after it are not owed; the
            whole notice stays the measure of a day.
    """

    first_day: date
    last_day: date
    band: NoticeBand
    absent_days: int = 0
    week_days: int | None = None
    holidays: NationalHolidays | None = None
    absences: tuple[tuple[date, date], ...] = ()
    added_days: int = 0
    ends_by: date | None = None

    @property
    def days(self) -> int:
        """Calendar days of notice, the absent ones included."""
        return (self.last_day - self.first_day).days + 1

    def counts(self, day: date) -> bool:
        """Return whether the notice counts ``day``.

        Returns:
            Every day of a band in calendar time; a working day, not a
            national holiday, of a band in working days; never an absent day.
        """
        if any(first <= day <= last for first, last in self.absences):
            return False
        if self.week_days is None:
            return True
        return day.weekday() < self.week_days and not (
            self.holidays is not None and self.holidays.is_holiday(day)
        )

    def _counted(self, start: date, last: date) -> int:
        return sum(
            self.counts(start + timedelta(days=n))
            for n in range(max((last - start).days + 1, 0))
        )

    @property
    def counted(self) -> int:
        """Days of notice counted, in the unit of the band, less the absent ones."""
        if self.week_days is None and not self.absences:
            return self.days - self.absent_days
        return self._counted(self.first_day, self.last_day)

    def unworked_days(self, ended_on: date) -> int:
        """Return the days of notice after the last day of employment.

        Returns:
            The days counted after it, in the unit of the band (working days
            for a band in working days, so that a Friday and the Sunday after
            leave the same notice), none past :attr:`ends_by`; zero when
            the employment lasts it all.
        """
        start = max(ended_on + _DAY, self.first_day)
        last = min(self.last_day, self.ends_by or self.last_day)
        if self.week_days is None:
            return max((last - start).days + 1, 0)
        return self._counted(start, last)


def half_or_end(day: date) -> date:
    """Return ``day`` if it is the 15th or a month's last day, else the next of them.

    Returns:
        The 15th of the month up to it, else the month's last day.
    """
    if day.day <= 15:
        return day.replace(day=15)
    return day.replace(day=calendar.monthrange(day.year, day.month)[1])


def next_monday(received_on: date) -> date:
    """Return the first Monday after ``received_on``.

    Returns:
        The Monday of the week after, for an act received on a Monday.
    """
    return received_on + timedelta(days=7 - received_on.weekday())


_MONTH_STARTS = {
    NoticeStart.FIRST_OR_SIXTEENTH: frozenset({1, 16}),
    NoticeStart.FIRST_OR_FIFTEENTH: frozenset({1, 15}),
}


def first_day(
    starts: NoticeStart, received_on: date, work_pattern: WorkPattern | None = None
) -> date:
    """Return the first day of a notice ``starts`` gives an act of ``received_on``.

    Returns:
        The day itself for :attr:`NoticeStart.SAME_DAY`; the next Monday,
        or the next 1st, 15th, 16th or last day of a month the start names;
        or the first scheduled weekday of the next week; the day after
        otherwise. An unstated schedule uses Monday for an internal date
        only; the pricing path asks for the schedule before computing pay.
    """
    if starts is NoticeStart.SAME_DAY:
        return received_on
    if starts is NoticeStart.MONDAY:
        return next_monday(received_on)
    if starts is NoticeStart.NEXT_WORKING_WEEK:
        hours = () if work_pattern is None else work_pattern.weekday_hours or ()
        offset = next((index for index, value in enumerate(hours) if value), 0)
        return next_monday(received_on) + timedelta(days=offset)
    day = received_on + _DAY
    if starts is NoticeStart.FIFTEENTH_OR_MONTH_END:
        return half_or_end(day)
    days = _MONTH_STARTS.get(starts)
    while days is not None and day.day not in days:
        day += _DAY
    return day


def notice_period(
    band: NoticeBand,
    received_on: date,
    starts: NoticeStart = NoticeStart.DAY_AFTER,
    *,
    work_pattern: WorkPattern | None = None,
) -> NoticePeriod:
    """Return the notice ``band`` opens on an act received on ``received_on``.

    The notice is a term of the obligation, computed as art. 1187 c.c.
    says, by art. 2963 c.c.: the day of receipt is not counted, a term of
    months ends on the day of the last month corresponding to the day of
    receipt, or on the last day of a month without it; the days of the band
    follow.  A notice of one month on an act of 28 February ends on 28
    March, one of 31 January on 28 February.  The extension of a term
    ending on a holiday (art. 2963 c. 3) concerns the act owed at the
    term, not the length of the notice, and is not applied.

    A CCNL whose notice starts on the 1st or the 16th (or the 15th) of a
    month runs it from the first such day after the act, for its months and
    days: 60 days on an act of 10 March run from 16 March to 14 May.  A
    CCNL that adds the days up to the 1st or the 16th runs the notice from
    the day after the act to the end of the band counted from that day: 2
    months on an act of 10 March run from 11 March to 15 May.  One that adds
    the days up to the 15th or the month's end runs the band from that day:
    4 months on an act of 9 March run from 10 March to 14 July, 3 months on
    one of 19 March from 20 March to 30 June.  A
    CCNL whose notice starts on the day the act is received counts that day,
    departing from art. 2963: 2 months on an act of 10 March run from 10
    March to 9 May.

    Returns:
        The first and last day of notice.
    """
    if starts is NoticeStart.DAY_AFTER:
        last = add_months(received_on, band.months) + timedelta(days=band.days)
        return NoticePeriod(received_on + _DAY, last, band)
    if starts is NoticeStart.FIFTEENTH_OR_MONTH_END_WITH_GAP:
        first = received_on + _DAY
        anchor = half_or_end(first)
        last = add_months(anchor - _DAY, band.months) + timedelta(days=band.days)
        return NoticePeriod(first, last, band, added_days=(anchor - first).days)
    if starts is NoticeStart.FIRST_OR_SIXTEENTH_WITH_GAP:
        anchor = first_day(NoticeStart.FIRST_OR_SIXTEENTH, received_on)
        last = add_months(anchor, band.months) + timedelta(days=band.days) - _DAY
        first = received_on + _DAY
        return NoticePeriod(first, last, band, added_days=(anchor - first).days)
    first = first_day(starts, received_on, work_pattern)
    last = add_months(first, band.months) + timedelta(days=band.days) - _DAY
    return NoticePeriod(first, last, band)
