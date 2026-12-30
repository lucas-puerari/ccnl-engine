"""The INPS share of the days of a sick segment, and its part of the ratei."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sickness.base.rules import indemnified_days, weekdays_only
from italian_payroll_engine.sickness.day.rules import SickDayKind

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.sickness.day.rules import SickDaySegment
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = ["CalendarAdvance", "inps_share", "ratei_of", "rounding_of"]

_ZERO = Decimal(0)


@dataclass
class CalendarAdvance:
    """Keep the rounding of a calendar-only INPS segment across a dated split.

    Ordinary salary-bearing segments retain their existing rounding. Adjacent
    segments at the same statutory daily amount round together when one of
    them has no contractual units.
    """

    key: tuple[str, Decimal] | None = None
    last: date | None = None
    raw: Decimal = _ZERO
    calendar_only: bool = False

    def rounding(
        self,
        key: tuple[str, Decimal],
        span: tuple[date, date],
        amount: Decimal,
        *,
        calendar_only: bool,
    ) -> Decimal:
        """Book the current advance at the cumulative calendar value.

        Returns:
            The adjustment to the segment's individually rounded amount.
        """
        first, last = span
        previous = _ZERO
        if (
            (calendar_only or self.calendar_only)
            and key == self.key
            and self.last == first - timedelta(days=1)
        ):
            previous = self.raw
        self.key, self.last = key, last
        self.raw, self.calendar_only = previous + amount, calendar_only
        return money(self.raw) - money(previous) - money(amount)


def rounding_of(
    advance: CalendarAdvance | None,
    episode_id: str,
    segment: SickDaySegment,
    inps_base: Decimal | None,
    terms: SicknessTerms,
    unit: Decimal,
) -> Decimal:
    """Round a supplied calendar benefit without losing its fractional cents.

    Returns:
        The carry of the advance, zero for non-advanced or quota-based INPS.
    """
    if (
        advance is None
        or inps_base is None
        or segment.inps_direct
        or segment.kind in {SickDayKind.CARENZA, SickDayKind.FIXED_TERM_LIMIT}
    ):
        return _ZERO
    daily = inps_base * segment.inps_rate
    return advance.rounding(
        (episode_id, daily),
        (segment.first, segment.last),
        daily * _calendar_days(segment, terms),
        calendar_only=not unit,
    )


def _calendar_days(segment: SickDaySegment, terms: SicknessTerms) -> int:
    """Apply the statutory calendar rather than the contractual pay quota.

    Returns:
        The days of the segment that qualify for INPS.
    """
    first, last = segment.first, segment.last
    holidays = (
        frozenset() if terms.holidays is None else terms.holidays.between(first, last)
    )
    return indemnified_days(first, last, holidays, weekdays=weekdays_only(terms))


def inps_share(
    segment: SickDaySegment,
    base: Decimal,
    inps_base: Decimal | None,
    terms: SicknessTerms,
) -> Decimal:
    """Return the INPS share of the days of one segment.

    Returns:
        The INPS daily base times the days of the segment INPS pays, when
        known; else the CCNL pay of its units; times the INPS rate.
    """
    if inps_base is None:
        return money(base * segment.inps_rate)
    return money(inps_base * _calendar_days(segment, terms) * segment.inps_rate)


def ratei_of(
    segment: SickDaySegment,
    inps_base: Decimal | None,
    terms: SicknessTerms,
    integration: Decimal,
    share: Decimal,
) -> Decimal:
    """Return the INPS share of a segment that stands for the extra months.

    An indemnity above the CCNL pay is the worker's, "da parte dell'azienda
    non si fara luogo ne a pagamenti ne a ritenute" (Autoscuole art. 23 D c.
    6): a segment without a top-up records nothing.  The share is the same
    when INPS pays the worker directly.

    Returns:
        ``share`` of the INPS share of the days, unrounded; zero without a
        top-up or a daily base.
    """
    if not integration or inps_base is None:
        return Decimal(0)
    return share * inps_share(segment, Decimal(0), inps_base, terms)
