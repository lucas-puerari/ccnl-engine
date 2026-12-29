"""Weekly rest dates for holiday coincidence calculations."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class RestDays:
    """The stated rest dates, or the regular weekday when dates are absent."""

    weekday: int
    dates: frozenset[date] | None = None

    def falls_on(self, day: date) -> bool:
        """Whether the holiday falls on a weekly rest day.

        Returns:
            Membership in the stated dates, or the regular weekday.
        """
        return (
            day in self.dates
            if self.dates is not None
            else day.weekday() == self.weekday
        )
