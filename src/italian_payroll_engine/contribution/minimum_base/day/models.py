"""The time of a month the worker is not paid for, as the INPS minimum counts it."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.contribution.minimum_base.results import (
        MinimumBaseReason,
    )

__all__ = ["NO_ABSENCE", "WHOLE_MONTH", "AbsentTime"]

#: Days of a month absent on every working day: no month has more.
WHOLE_MONTH = 27


@dataclass(frozen=True)
class AbsentTime:
    """The unpaid absences of a month.

    Attributes:
        days: Fewest days of a six-day week without any pay the absences can
            take, :data:`WHOLE_MONTH` when no working day is left.
        most: Most of them, the same when only one count is possible.
        hours: Hours not paid, what a part time is counted on; ``None`` when
            an absence goes past the employed days of the month or is paid
            in part.
        reason: Why the days have several counts or the hours none, ``None``
            when both are known.
    """

    days: int = 0
    most: int = 0
    hours: Decimal | None = Decimal(0)
    reason: MinimumBaseReason | None = None

    @property
    def any(self) -> bool:
        """Whether some time of the month is, or may be, without pay."""
        return self.most != 0 or self.hours != 0

    def days_paid(self, month: int) -> tuple[int, int]:
        """Return the most and the fewest days left to pay.

        Returns:
            ``month``, the days of the month paid in full, less :attr:`days`
            and less :attr:`most`.
        """
        return max(month - self.days, 0), max(month - self.most, 0)

    def hours_paid(self, month: Decimal) -> Decimal:
        """Return the hours left to pay of a month of ``month`` hours.

        Returns:
            ``month`` less :attr:`hours`; zero when no working day is left.
        """
        left = month - (self.hours or 0)
        return Decimal(0) if self.days == WHOLE_MONTH else max(left, Decimal(0))


#: A month without unpaid absences.
NO_ABSENCE = AbsentTime()
