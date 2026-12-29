"""The days of weekly rest a holiday is compared with."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

if TYPE_CHECKING:
    import datetime as dt

    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["RestDays"]


@dataclass(frozen=True)
class RestDays:
    """The weekly rest of the worker: a day of the week, or the dates stated.

    Attributes:
        weekday: Day of the week, Monday 0 and Sunday 6.
        dates: Days of rest of the month of a worker whose rest rotates, in
            the place of ``weekday``; ``None`` when it does not.
    """

    weekday: int
    dates: frozenset[dt.date] | None = None

    @classmethod
    def of(cls, request: PeriodCalculationRequest) -> Self:
        """Return the weekly rest of the worker of ``request``.

        Returns:
            Its weekday, and the dates of a rest that rotates.
        """
        return cls(request.weekly_rest_day.number, request.weekly_rest_days)

    def falls_on(self, day: dt.date) -> bool:
        """Return whether ``day`` is a day of weekly rest.

        Returns:
            True on one of the dates stated, else on the weekday.
        """
        if self.dates is not None:
            return day in self.dates
        return day.weekday() == self.weekday
