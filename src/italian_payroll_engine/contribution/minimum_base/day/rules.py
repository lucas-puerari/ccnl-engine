"""How many days of the INPS minimum the unpaid absences of a month take.

INPS counts six days a week for a worker paid by the month also when the
hours are spread on five ("Se il lavoratore è retribuito mensilmente e lavora
con settimana corta, le giornate da considerare sono sempre sei", INPS,
Minimali di retribuzione per lavoratori all'estero e part-time, 4 October
2024), and 26 days in a month paid in full; the days declared are a whole
number and must fit the weeks of the month (UniEmens technical document 4.33,
pp. 55-56, ``<GiorniRetribuiti>``).  Our reading of the two texts:

- each day of absence is one day, and a week absent on all its working days
  is its six days;
- some days of a week of five are one day each or the 1.20 of INPS circ.
  64/1998 (17 days of a short week are 20, 18 are 22): one or two days are
  the same in both counts, three or four are not;
- a day paid for some of its hours is a day paid (INPS circ. 205/1995:
  "giornate complessivamente retribuite (sia in misura intera che in misura
  ridotta)").

An absence that does not say which whole days it takes has several counts
too: the fewest and the most days are kept, and the minimum is fixed when
all of them give the same base.  Hours stated in one total on fewer dates than
they take (``AbsenceEvent.hours``) can take any day of the month.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.minimum_base.day.models import (
    WHOLE_MONTH,
    AbsentTime,
)
from italian_payroll_engine.contribution.minimum_base.results import MinimumBaseReason

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence
    from collections.abc import Set as AbstractSet

    from italian_payroll_engine.absence.inputs import AbsenceEvent

__all__ = ["WorkedWeek", "absent_time", "span_dates", "working_days"]

_SUNDAY = 6
_SHORT_WEEK, _LONG_WEEK = 5, 6
_CENT = Decimal("0.01")
_NONE: frozenset[date] = frozenset()


@dataclass(frozen=True)
class WorkedWeek:
    """The working days of the week of the worker.

    Attributes:
        hours: Hours of each working day by weekday, Monday 0.
        stated: Whether the caller states the days; else five are assumed.
        exact_days: Count only scheduled days, without six-day conversion.
    """

    hours: Mapping[int, Decimal]
    stated: bool
    exact_days: bool = False

    def works(self, day: date) -> bool:
        """Return whether ``day`` is a working day.

        Returns:
            ``True`` for a day of the week with hours.
        """
        return day.weekday() in self.hours

    def fills(self, day: date, hours: Decimal) -> bool | None:
        """Return whether ``hours`` of absence take the whole ``day``.

        Returns:
            ``None`` when they would fill the day of a week of six and the
            caller does not state the days of the week.
        """
        if hours >= self.hours[day.weekday()].quantize(_CENT, ROUND_DOWN):
            return True
        maybe = not self.stated and hours >= self._shortest(self.hours[day.weekday()])
        return None if maybe else False

    def _shortest(self, whole: Decimal) -> Decimal:
        """Return the fewest hours a working day of ``whole`` hours can have.

        Returns:
            Its hours, those of a week of six when the days are not stated.
        """
        fewest = whole if self.stated else whole * _SHORT_WEEK / _LONG_WEEK
        return fewest.quantize(_CENT, ROUND_DOWN)

    def exceeds(self, days: Iterable[date], hours: Decimal) -> bool:
        """Return whether ``hours`` of absence take more days than ``days``.

        Returns:
            ``True`` when what ``days`` leave of them is another working day
            at least; a Saturday of a week not stated may be worked.
        """
        longest = max(self.hours.values())
        maybe = {} if self.stated else {_SUNDAY - 1: longest}
        worked = {**maybe, **self.hours}
        room = sum((worked.get(day.weekday(), Decimal(0)) for day in days), Decimal(0))
        return hours - room >= self._shortest(min(self.hours.values()))


def span_dates(span: tuple[date, date]) -> tuple[date, ...]:
    """Return the calendar days of ``span``, both ends included.

    Returns:
        The days in order.
    """
    first, last = span
    return tuple(first + timedelta(days=n) for n in range((last - first).days + 1))


def working_days(days: Sequence[date]) -> int:
    """Return the days of a six-day week, Monday to Saturday, among ``days``.

    Returns:
        The days other than Sundays.
    """
    return sum(1 for day in days if day.weekday() < _SUNDAY)


def _taken(
    event: AbsenceEvent, week: WorkedWeek
) -> tuple[frozenset[date], frozenset[date]] | None:
    """Return the days ``event`` leaves without pay for sure, and at most.

    ``working_days`` counts the Saturdays of a CCNL with 26 daily quotas also
    for a worker on five days, so they are possible days of a week the
    caller does not state.

    Returns:
        The working days of the event when its ``working_days``, its hours
        or ``no_pay_due`` take all of them, at most with the Saturdays of a
        week not stated; ``None`` when it does not say which days it takes.
    """
    held = frozenset(day for day in event.days if week.works(day))
    six = frozenset(day for day in event.days if day.weekday() < _SUNDAY)
    if event.working_days == len(held):
        return held, held
    if event.working_days == len(six) or (six and not held and not week.stated):
        return held, held if week.stated else six
    if event.no_pay_due:
        return held, held
    whole = sum((week.hours[day.weekday()] for day in held), Decimal(0))
    filled = held and event.hours >= whole.quantize(_CENT, ROUND_DOWN)
    return (held, held) if event.working_days is None and filled else None


def _absent_days(
    absences: Sequence[AbsenceEvent], week: WorkedWeek
) -> tuple[frozenset[date], frozenset[date], bool]:
    """Return the days the absences leave without any pay.

    Returns:
        The days each holds whole and those the hours of several fill
        together, for sure and at most; whether each says which days it
        takes, but for those of a week not stated.
    """
    by_day: defaultdict[date, Decimal] = defaultdict(Decimal)
    sure: set[date] = set()
    possible: set[date] = set()
    told = True
    for event in absences:
        day = event.event_date
        hours_only = event.working_days is None and not event.no_pay_due
        if hours_only and event.days == (day,) and week.works(day):
            by_day[day] += event.hours
            continue
        taken = _taken(event, week)
        certain, most = taken or (_NONE, frozenset(event.days))
        told = told and taken is not None
        sure |= certain
        possible |= most
    for day, hours in by_day.items():
        filled = week.fills(day, hours)
        sure |= {day} if filled else _NONE
        possible |= _NONE if filled is False else {day}
    return frozenset(sure), frozenset(possible | sure), told


def _totals(absences: Sequence[AbsenceEvent], week: WorkedWeek) -> list[AbsenceEvent]:
    """Return the absences whose hours are a total no date of theirs holds.

    Returns:
        Those of the same dates that together state the hours of more days;
        ``working_days`` and the dates of a leave without pay say the days.
    """
    timed = [
        event
        for event in absences
        if event.working_days is None and not (event.no_pay_due and event.end_date)
    ]
    hours: defaultdict[tuple[date, ...], Decimal] = defaultdict(Decimal)
    for event in timed:
        hours[event.days] += event.hours
    return [event for event in timed if week.exceeds(event.days, hours[event.days])]


def _week_days(
    absent: frozenset[date], monday: date, month: frozenset[date], week: WorkedWeek
) -> tuple[int, int]:
    """Return the days of a six-day week the absences of one week take.

    Args:
        absent: Days without pay of the month.
        monday: First day of the week.
        month: Employed days of the month.
        week: The working days of the worker.

    Returns:
        The fewest and the most: one each in a week of six working days; the
        days of the week in the month, Sunday apart, when every working day
        of the week is absent; else one for each working day, and at most
        the share of six they are of a shorter week.
    """
    days = span_dates((monday, monday + timedelta(days=_SUNDAY)))
    count = len(absent.intersection(days))
    if len(week.hours) >= _LONG_WEEK:
        return count, count
    whole = working_days([day for day in days if day in month])
    if absent.issuperset(day for day in days if week.works(day)):
        return whole, whole
    worked = sum(1 for day in days if day in absent and week.works(day))
    share = Decimal(worked * _LONG_WEEK) / len(week.hours)
    longest = int(share.quantize(Decimal(1), ROUND_HALF_UP))
    return worked, min(whole, max(count, longest))


def _count(
    absent: frozenset[date], month: frozenset[date], week: WorkedWeek
) -> tuple[int, int]:
    """Return the fewest and the most days ``absent`` takes in the month.

    Returns:
        The sums over the weeks; :data:`WHOLE_MONTH` when no working day of
        the month is left.
    """
    if week.exact_days:
        count = sum(week.works(day) for day in absent)
        return count, count
    if absent.issuperset(day for day in month if week.works(day)):
        return WHOLE_MONTH, WHOLE_MONTH
    mondays = {day - timedelta(days=day.weekday()) for day in absent}
    counts = [_week_days(absent, monday, month, week) for monday in mondays]
    return sum(low for low, _ in counts), sum(high for _, high in counts)


def absent_time(
    absences: Sequence[AbsenceEvent],
    span: tuple[date, date],
    week: WorkedWeek,
    partly_paid: AbstractSet[str | None] = frozenset(),
) -> AbsentTime:
    """Return the time of a month its unpaid absences leave without pay.

    Args:
        absences: The unpaid absences of the run, at least one.
        span: First and last employed day of the month.
        week: The working days of the worker.
        partly_paid: Reasons of absence the CCNL pays in part.

    Returns:
        The days and the hours, with the reason of what they do not say.
        Those of an absence past the month or paid in part are not known, nor
        are the days of hours stated in one total.
    """
    month = frozenset(span_dates(span))
    unread = [
        event
        for event in absences
        if event.reason in partly_paid or not month.issuperset(event.days)
    ]
    totals = _totals(absences, week)
    read = [event for event in absences if event not in {*unread, *totals}]
    sure, possible, told = _absent_days(read, week)
    possible |= month.intersection(day for event in unread for day in event.days)
    if totals:
        told, possible = False, month
    fewest, most = _count(sure, month, week)[0], _count(possible, month, week)[1]
    hours = sum((event.hours for event in absences), Decimal(0))
    if fewest == most and not unread:
        return AbsentTime(fewest, most, hours)
    reason = MinimumBaseReason.WEEK_PARTLY_ABSENT
    if unread or not told:
        reason = MinimumBaseReason.ABSENCE_IN_MONTH
    elif sure != possible:
        reason = MinimumBaseReason.WEEK_DAYS_UNKNOWN
    return AbsentTime(fewest, most, None if unread else hours, reason)
