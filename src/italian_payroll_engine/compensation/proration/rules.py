"""Share of a monthly pay a partly employed month carries.

When a partly employed month is prorated, the calculation uses the daily
quotas of the days that the employment covers. The decision to pay a whole
month when the span covers the worker's schedule is separate. The daily quota
is the one the CCNL sets for its unpaid absences
(:class:`~italian_payroll_engine.absence.models.DailyDivisorMethod`), so a
hire, a termination and an absence count the same payable days:

- ``by_22``: one twenty-second per employed Monday to Friday;
- ``by_26``: one twenty-sixth per employed Monday to Saturday; Sundays are
  not paid days, a public holiday on a weekday is;
- ``by_30``: one thirtieth per employed day of a 30-day commercial month: a
  span that reaches the last day of the month runs to day 30, and day 31
  counts as day 30. Hire and termination always use these calendar quotas,
  even when employment covers every scheduled working day;
- ``by_hourly``: ``daily_hours / hourly_divisor`` per employed Monday to
  Friday;
- ``by_month_hours``: one share per employed Monday to Friday out of the
  Mondays to Fridays of the month, its working days;
- ``by_25``: one twenty-fifth per employed Monday to Saturday, the days of
  the twenty-sixth (Attività minerarie operai art. 10 c. 2, impiegati art. 6
  c. 2: "La retribuzione giornaliera si ottiene dividendo la retribuzione
  mensile per 25"; Vetro art. 28, lampade e display).

With ``absent_past_half`` a span of at least half the payable days of its
month is paid the monthly pay less the quotas of the days it does not
cover (Attività minerarie operai art. 9 c. 5: "si procede alla
corresponsione delle quote giornaliere corrispondenti alle presenze, quando
queste non raggiungono metà mese.  Si procede invece alla detrazione dal
totale della retribuzione mensile delle quote giornaliere corrispondenti
alle assenze in tutti gli altri casi").

With ``less_hours`` a ``by_hourly`` month is paid the monthly pay less the
hours of the days it does not cover (Chimica art. 16 point 1 b: "verrà
detratta la retribuzione afferente le ore non lavorate"), what an unpaid
absence of the same days leaves: up to half of the month off every hour is
deducted, past it the hours worked keep one hourly quota each
(:func:`italian_payroll_engine.absence.month.rules.deduction_limit`).  A worker hired on
Monday 2 February has missed no hour and is paid the whole month; a span
without a Monday to Friday is paid nothing.

The weeks above end with a Sunday of rest.  For a worker who rests on another
day (``rest_day``) the week ends with that day: Mondays to Saturdays are the
six days that are not of rest, and Mondays to Fridays leave out the day before
it too.  No CCNL text the bundle holds names the second free day of such a
week: the day before is the reading of the engine.  ``by_30`` counts every day.

The share never exceeds one monthly pay: a month with more payable days
than the divisor (27 Mondays to Saturdays) pays the full month.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import Decimal

from italian_payroll_engine.absence.models import DailyDivisorMethod

__all__ = ["SUNDAY", "MonthProration", "month_working_days", "payable_days"]

#: ``date.weekday()`` of the ordinary day of weekly rest.
SUNDAY = 6
_ZERO = Decimal(0)
_ONE = Decimal(1)
_WEEK = 7
_COMMERCIAL_MONTH = 30
_SATURDAY = 5
_FRIDAY = 4
_DIVISORS = {
    DailyDivisorMethod.BY_22: Decimal(22),
    DailyDivisorMethod.BY_25: Decimal(25),
    DailyDivisorMethod.BY_26: Decimal(26),
    DailyDivisorMethod.BY_30: Decimal(_COMMERCIAL_MONTH),
}
_MONDAY_TO_SATURDAY = frozenset({DailyDivisorMethod.BY_25, DailyDivisorMethod.BY_26})


def _weekdays(first: date, last: date, last_weekday: int, rest_day: int) -> int:
    """Return the days from ``first`` to ``last`` up to ``last_weekday``.

    Returns:
        Days whose place in the week that ends with ``rest_day`` is at most
        ``last_weekday``, the first being 0.
    """
    span = (last - first).days + 1
    return sum(
        1
        for i in range(span)
        if (first + timedelta(days=i - rest_day - 1)).weekday() <= last_weekday
    )


def _commercial_days(first: date, last: date) -> int:
    """Return the days of a 30-day commercial month from ``first`` to ``last``.

    Returns:
        ``end - start + 1``, with ``end`` 30 when ``last`` closes its month
        and ``start`` capped at 30.
    """
    month_end = calendar.monthrange(last.year, last.month)[1]
    end = _COMMERCIAL_MONTH if last.day == month_end else last.day
    return end - min(first.day, _COMMERCIAL_MONTH) + 1


def month_working_days(day: date, rest_day: int = SUNDAY) -> Decimal:
    """Return the Mondays to Fridays of the month of ``day``.

    ``rest_day`` is the weekly rest of the worker (:func:`payable_days`).

    Returns:
        The divisor of ``by_month_hours`` for that month.
    """
    month_end = calendar.monthrange(day.year, day.month)[1]
    first, last = day.replace(day=1), day.replace(day=month_end)
    return Decimal(_weekdays(first, last, _FRIDAY, rest_day))


def payable_days(
    method: DailyDivisorMethod, first: date, last: date, rest_day: int = SUNDAY
) -> int:
    """Return the payable days of the employed span ``first``-``last``.

    Both days are in the same calendar month, ``first`` not after ``last``.
    ``rest_day`` is the ``date.weekday()`` of the weekly rest.

    Returns:
        Mondays to Saturdays for ``by_25`` and ``by_26``, commercial-month
        days for ``by_30``, Mondays to Fridays for ``by_22``, ``by_hourly``
        and ``by_month_hours``; the same days of the week that ends with
        ``rest_day``.
    """
    if method is DailyDivisorMethod.BY_30:
        return _commercial_days(first, last)
    if method in _MONDAY_TO_SATURDAY:
        return _weekdays(first, last, _SATURDAY, rest_day)
    return _weekdays(first, last, _FRIDAY, rest_day)


@dataclass(frozen=True)
class MonthProration:
    """Payable days of a partly employed month and the share they pay.

    Attributes:
        method: Daily divisor method of the CCNL.
        first: First employed day of the month.
        last: Last employed day of the month.
        days: Payable days from ``first`` to ``last``.
        divisor: Days (``by_25``, ``by_26``, ``by_30``, ``by_month_hours``)
            or hours (``by_hourly``) of one monthly pay.
        daily_hours: Hours of one payable day, ``by_hourly`` only.
        absent_days: Payable days of the month the span does not cover,
            when they are deducted from the monthly pay instead (the span
            covers at least half of them under ``absent_past_half``, or
            any number of them under ``less_hours``);
            ``None`` pays the days covered.
        least: Units paid at least when the days not covered are deducted.
        fixed_units: Units a clause pays whatever the days of the span;
            ``None`` counts them.
    """

    method: DailyDivisorMethod
    first: date
    last: date
    days: int
    divisor: Decimal
    daily_hours: Decimal | None = None
    absent_days: int | None = None
    least: Decimal = _ZERO
    fixed_units: Decimal | None = None

    @classmethod
    def of(
        cls,
        method: DailyDivisorMethod,
        span: tuple[date, date],
        *,
        hourly_divisor: Decimal | None = None,
        daily_hours: Decimal | None = None,
        absent_past_half: bool = False,
        less_hours: bool = False,
        rest_day: int = SUNDAY,
    ) -> MonthProration | None:
        """Return the proration of ``span`` under ``method``.

        Args:
            method: Daily divisor method of the CCNL.
            span: First and last employed day of the month.
            hourly_divisor: Monthly hours of the CCNL, read by ``by_hourly``.
            daily_hours: Hours of one day, read by ``by_hourly``.
            absent_past_half: Whether a span of half the payable days of
                the month or more deducts the days it does not cover.
            less_hours: Whether every span deducts the hours of the days
                it does not cover, read by ``by_hourly``.
            rest_day: Weekly rest of the worker (:func:`payable_days`).

        Returns:
            The proration, ``None`` for ``by_hourly`` without both hour
            figures: the rule is then incomplete.
        """
        first, last = span
        if method is DailyDivisorMethod.BY_MONTH_HOURS:
            divisor: Decimal | None = month_working_days(first, rest_day)
        else:
            divisor = _DIVISORS.get(method, hourly_divisor)
        hourly = method is DailyDivisorMethod.BY_HOURLY
        if divisor is None or (hourly and daily_hours is None):
            return None
        days = payable_days(method, first, last, rest_day)
        month_end = first.replace(day=calendar.monthrange(first.year, first.month)[1])
        month = payable_days(method, first.replace(day=1), month_end, rest_day)
        by_absence = less_hours or (absent_past_half and 2 * days >= month)
        least = _ZERO
        if less_hours and daily_hours is not None:
            half_off = divisor - month // 2 * daily_hours
            least = min(days * daily_hours, half_off)
        return cls(
            method=method,
            first=first,
            last=last,
            days=days,
            divisor=divisor,
            daily_hours=daily_hours if hourly else None,
            absent_days=month - days if by_absence and days else None,
            least=least,
        )

    @property
    def units(self) -> Decimal:
        """Payable days, or payable hours for ``by_hourly``.

        The divisor less the days not covered when those are deducted,
        never below :attr:`least`; :attr:`fixed_units` when a clause sets them.
        """
        if self.fixed_units is not None:
            return self.fixed_units
        each = self.daily_hours or _ONE
        if self.absent_days is not None:
            return max(self.divisor - self.absent_days * each, self.least)
        return self.days * each

    def paying(self, share: Decimal) -> MonthProration:
        """Return the proration that pays ``share`` of the month.

        Returns:
            A copy worth that share of the divisor, whatever its days.
        """
        return replace(self, fixed_units=self.divisor * share)

    @property
    def absent_hours(self) -> Decimal | None:
        """Hours not worked the monthly pay loses, ``None`` for any other span."""
        if self.absent_days is None or self.daily_hours is None:
            return None
        return self.divisor - self.units

    @property
    def full(self) -> bool:
        """Whether the span is worth at least one monthly pay."""
        return self.units >= self.divisor
