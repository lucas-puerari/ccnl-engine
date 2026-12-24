"""The pay chains of a month, whole and by the stretches of its terms.

The month pays the mean of its stretches.  What is due for a day, or at the
end, is the pay in force instead: FIPE art. 135 c. 5 pays the ferie "la
normale retribuzione in atto", Commercio art. 158 the permits "con la
retribuzione di fatto [...] in atto al momento della scadenza".
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.change.rules import blended_segments

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.compensation.change.rules import MonthSegment
    from ccnl_engine.compensation.element.types import MonthlyPayChain

__all__ = ["MonthChains"]


@dataclass(frozen=True)
class MonthChains:
    """The pay chains of a fully employed regular month.

    Attributes:
        month: Chain the month pays, the mean of its stretches.
        full_time: The same at full time.
        stretches: First day and chain of each stretch, in day order; empty
            when the terms hold the whole month.
        full_stretches: The full-time chain of each stretch, in the same order.
        segments: The level and the weekly hours of each stretch, in the same
            order.
    """

    month: MonthlyPayChain
    full_time: MonthlyPayChain
    stretches: tuple[tuple[date, MonthlyPayChain], ...] = ()
    full_stretches: tuple[MonthlyPayChain, ...] = ()
    segments: tuple[MonthSegment, ...] = ()

    def on(self, day: date) -> MonthlyPayChain:
        """Return the chain in force on ``day`` of the month.

        Returns:
            The chain of the stretch that holds the day.
        """
        found = self.month
        for starts_on, chain in self.stretches:
            if starts_on <= day:
                found = chain
        return found

    @property
    def closing(self) -> MonthlyPayChain:
        """Chain in force at the end of the month."""
        return self.stretches[-1][1] if self.stretches else self.month

    def parts(self, first: date, last: date) -> tuple[tuple[date, date], ...]:
        """Return the days of a span on each stretch.

        Returns:
            First and last day of the span on each stretch it touches, in
            day order.
        """
        found: list[tuple[date, date]] = []
        until = last
        for starts_on, _ in reversed(self.stretches):
            start = max(first, starts_on)
            if start <= until:
                found.append((start, until))
                until = starts_on - timedelta(days=1)
        return tuple(reversed(found))

    def over(
        self, days: tuple[date, ...]
    ) -> tuple[int, MonthlyPayChain, MonthlyPayChain] | None:
        """Return the stretch and the chains of the days of an event.

        Returns:
            Position of the last stretch the days touch, the chain and the
            full-time chain in force on them, their mean by day when a change
            falls between them; ``None`` when no stretch holds a day.
        """
        starts = [day for day, _ in self.stretches]
        held = Counter(sum(start <= day for start in starts) - 1 for day in days)
        held.pop(-1, None)
        if not held:
            return None
        total = held.total()
        shares = [(n, Decimal(count) / total) for n, count in sorted(held.items())]
        return (
            max(held),
            blended_segments(tuple((self.stretches[n][1], s) for n, s in shares)),
            blended_segments(tuple((self.full_stretches[n], s) for n, s in shares)),
        )
