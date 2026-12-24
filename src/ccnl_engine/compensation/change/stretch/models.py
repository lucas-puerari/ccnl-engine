"""The pay chains of a month, whole and by the stretches of its terms.

The month pays the mean of its stretches.  What is due for a day, or at the
end, is the pay in force instead: FIPE art. 135 c. 5 pays the ferie "la
normale retribuzione in atto", Commercio art. 158 the permits "con la
retribuzione di fatto [...] in atto al momento della scadenza".
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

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
    """

    month: MonthlyPayChain
    full_time: MonthlyPayChain
    stretches: tuple[tuple[date, MonthlyPayChain], ...] = ()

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
