"""The weight of the ratei of a window: each month at its hours and its share.

A rateo is paid at the hours it matured at (D.Lgs. 81/2015 art. 7 c. 1)
and, under a CCNL that pays only a share of a month the compulsory
maternity leave alone makes accrue, at that share.  The weight of a window
is the sum, month by month, of the ratei each month accrues times the
part-time ratio of its days
(:func:`~italian_payroll_engine.employment.change.services.stretch_ratio`) times its
share; the months up to the last day a state records keep the weight it
records.  The year plan, a run computed on its own and the state a run
leaves all weigh the ratei with :func:`window_weight`, so a plan resumed
from a state pays what the plan run without a break pays.
"""

from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.change.services import stretch_ratio
from italian_payroll_engine.extra_month.days.rules import absence_days

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual

__all__ = ["Share", "WindowWeight", "window_weight"]

_ZERO, _ONE = Decimal(0), Decimal(1)

#: The share of the ratei of one month, counted with the given days of the
#: window outside it.
type Share = Callable[[ExtraMonthAccrual, frozenset[date]], Decimal]


@dataclass(frozen=True, slots=True)
class WindowWeight:
    """The ratei of a window and their weight.

    Attributes:
        accrued: The ratei of the window.
        weighted: Each rateo times the ratio and the share it matured at.
    """

    accrued: Decimal
    weighted: Decimal

    def scale(self, paid: Decimal) -> Decimal:
        """Return the factor that pays the ratei at their weight.

        Args:
            paid: The part-time ratio of the run that pays them.

        Returns:
            The weight over the ratei times ``paid``; ``1`` without a
            rateo or hours.
        """
        if not self.accrued or not paid:
            return _ONE
        return self.weighted / (self.accrued * paid)


def window_weight(
    accrual_of: Callable[[frozenset[date]], ExtraMonthAccrual],
    ratios: tuple[tuple[date, Decimal], ...],
    prior: tuple[date, Decimal] | None = None,
    share: Share | None = None,
) -> WindowWeight:
    """Return the ratei of a window and their weight, month by month.

    Args:
        accrual_of: The ratei of the window with the given days not
            accruing; its end of employment ends the months counted.
        ratios: The part-time ratio in force from each date, in date order.
        prior: The last day and the weight a state records for the window;
            a day before the window counts nothing.
        share: The share each month is paid at; ``None`` pays every month
            whole.

    Returns:
        The ratei of the window, and the prior weight plus the ratei of
        each month after its day times the ratio of the month's days and
        its share.
    """
    whole = accrual_of(frozenset())
    if not whole.accrued:
        return WindowWeight(_ZERO, _ZERO)
    window = whole.window
    start, weighted = window.start, _ZERO
    if prior is not None and prior[0] >= window.start:
        start, weighted = prior[0] + timedelta(days=1), prior[1]
    end = window.end if whole.ended_on is None else min(window.end, whole.ended_on)
    first = date(window.start.year, window.start.month, 1)
    counted, days, by_days = _ZERO, _ZERO, _ZERO
    while first <= end:
        last = date(first.year, first.month, monthrange(first.year, first.month)[1])
        counted_from = max(first, window.start)
        others = absence_days(window.start, counted_from - timedelta(days=1))
        others |= absence_days(last + timedelta(days=1), window.end)
        month = accrual_of(others)
        factor = _ONE if share is None or not month.accrued else share(month, others)
        ratio = stretch_ratio(ratios, counted_from, min(last, end))
        if last >= start:
            weighted += month.accrued * ratio * factor
            counted += month.accrued
        length = Decimal((min(last, end) - counted_from).days + 1)
        days += length
        by_days += length * ratio * factor
        first = last + timedelta(days=1)
    # The ratei up to the prior weight's day are in it, the cumulated ones too.
    month_of_start = date(start.year, start.month, 1)
    before = (
        accrual_of(absence_days(month_of_start, window.end)).accrued
        if month_of_start > window.start
        else _ZERO
    )
    gap = whole.accrued - before - counted
    cumulated = gap * by_days / days if gap and days else _ZERO
    return WindowWeight(whole.accrued, weighted + cumulated)
