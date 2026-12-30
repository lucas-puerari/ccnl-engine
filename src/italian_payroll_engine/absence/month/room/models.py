"""What the absences of a month may still deduct from its pay."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

__all__ = ["MonthRoom", "StretchQuota"]

_ZERO = Decimal(0)


@dataclass(frozen=True)
class StretchQuota:
    """The pay of a day on one side of a change of terms.

    Attributes:
        starts_on: First day of the stretch.
        quota: The daily quota on it (:func:`~.quota.rules.day_quota`).
    """

    starts_on: date
    quota: Decimal


@dataclass(frozen=True)
class MonthRoom:
    """The room the suspensions and unpaid absences share in one month.

    Attributes:
        pay: Pay of the month the absences reduce.
        limit: The most the absences of whole days deduct together: the pay
            less one quota for each day paid.
        days_left: Payable days no absence covers, a part of a day when the
            hours are deducted.
        covered: Whether suspensions and absences without pay hold every
            payable day of the month: nothing of its pay is left.
        last_leave: Position in the events of the leave that takes the rest
            of a ``covered`` month, ``None`` when an unpaid absence does.
        taken: What the events posted so far deducted.
        by_the_hour: The part of ``taken`` deducted by the hour, on days that
            are paid for the rest.
    """

    pay: Decimal
    limit: Decimal
    days_left: Decimal | int
    covered: bool
    last_leave: int | None = None
    taken: Decimal = _ZERO
    by_the_hour: Decimal = _ZERO

    @property
    def left(self) -> Decimal:
        """The most the next absence deducts, never negative."""
        cash = self.pay - self.taken
        of_days = self.taken - self.by_the_hour
        return max(cash if self.covered else min(self.limit - of_days, cash), _ZERO)

    def after(self, deducted: Decimal, *, hours: bool) -> MonthRoom:
        """Return the room once an event has deducted ``deducted``.

        Returns:
            The room with the amount taken, by the hour when ``hours``.
        """
        return replace(
            self,
            taken=self.taken + deducted,
            by_the_hour=self.by_the_hour + (deducted if hours else _ZERO),
        )
