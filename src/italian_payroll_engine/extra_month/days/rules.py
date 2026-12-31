"""The calendar days of an absence and the working days of a span."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from functools import lru_cache
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.extra_month.schedule.models import ExtraMonthSchedule

__all__ = ["PlanAccrualDays", "absence_days", "twenty_sixths", "week_days"]

_TWENTY_SIX = Decimal(26)


@dataclass(frozen=True, slots=True)
class PlanAccrualDays:
    """The days of a competence year plan whose events bear on the ratei.

    A run computed on its own sees only its own events; in a year plan an
    accrual counted on a later run (a window paid in July) must also see
    the absences the plan states on the earlier runs.

    Attributes:
        non_accruing: Days of the plan that accrue no ratei.
        unknown: Days of the plan whose effect on the ratei is not known.
        extra_months: The extra months of the plan's calendar, with the
            month each is paid in (an override may move it); ``()`` reads
            the standard calendar of the CCNL.
        hours: The part-time ratio of the plan from each date, in date
            order: the months of a window before its first run (not
            covered by the bundle) weigh at their own hours; ``()`` weighs
            them at the run's.
    """

    non_accruing: frozenset[date]
    unknown: frozenset[date]
    extra_months: tuple[ExtraMonthSchedule, ...] = ()
    hours: tuple[tuple[date, Decimal], ...] = ()


@lru_cache(maxsize=512)
def absence_days(first: date, last: date) -> frozenset[date]:
    """Return every calendar day from ``first`` to ``last`` inclusive.

    The ratei of a year ask for the same months hundreds of times: the last
    ranges are kept.

    Returns:
        The days of the range, empty when ``last`` precedes ``first``.
    """
    span = (last - first).days + 1
    return frozenset(first + timedelta(days=i) for i in range(max(0, span)))


def week_days(
    first: date, last: date, excluded: frozenset[date], per_week: int = 6
) -> int:
    """Return the days from ``first`` to ``last`` among the first of each week.

    Args:
        first: First day of the span.
        last: Last day of the span.
        excluded: Days not counted.
        per_week: Days counted in each week from Monday: 6 to Saturday,
            5 to Friday.

    Returns:
        The days not in ``excluded`` whose weekday is below ``per_week``;
        zero when ``last`` precedes ``first``.
    """
    days = absence_days(first, last) - excluded
    return sum(1 for d in days if d.weekday() < per_week)


def twenty_sixths(
    first: date, last: date, length: int, excluded: frozenset[date], *, deducted: bool
) -> Decimal:
    """Return the share of a rateo a month served in part accrues in 26ths.

    Args:
        first: First day employed in the month.
        last: Last day employed in the month.
        length: Calendar days of the month.
        excluded: Days that accrue nothing.
        deducted: Each day from Monday to Saturday absent takes a
            twenty-sixth off, whatever the working days of the month.

    Returns:
        The days from Monday to Saturday served over 26, at most one; when
        ``deducted`` those employed (one for the whole month) less those
        absent, so a day of February costs as one of July.
    """
    served = week_days(first, last, excluded)
    if not deducted:
        return min(served / _TWENTY_SIX, Decimal(1))
    employed = week_days(first, last, frozenset())
    whole = (last - first).days + 1 == length
    share = Decimal(1) if whole else min(employed / _TWENTY_SIX, Decimal(1))
    return max(share - (employed - served) / _TWENTY_SIX, Decimal(0))
