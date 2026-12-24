"""The most the unpaid absences of a month deduct, of days and of hours.

The limit on the days (:func:`~ccnl_engine.absence.month.rules.deduction_limit`)
counts a day short of some hours as worked.  Those hours come on top of it at
the hourly quota (Logistica art. 61 c. 3, 1/168 each): the rest of the day is
paid as they leave it.  A day no absence touches is worked whole and keeps its
own quota all the same: 176 hours are more than 168, and would leave it
nothing.  The other reading deducts every hour, up to the pay.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.month.rules import deduction_limit, paid_quotas
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.absence.inputs import AbsenceEvent

__all__ = ["MonthLimit", "hours_deducted"]


@dataclass(frozen=True)
class MonthLimit:
    """The limit of the absences of one month.

    Attributes:
        pay: Pay of the month the quotas divide.
        quota: Pay of one payable day.
        month: Payable days of the employed span of the month.
        left: Payable days no absence holds whole.
        worked: Payable days no absence touches.
        hours: What the absences of hours deduct.
        per_day: Whether a clause deducts one quota for each day of absence:
            the month keeps one quota, whatever the hours.
        cap: Pay of the run, which no deduction exceeds.
    """

    pay: Decimal
    quota: Decimal
    month: int
    left: int
    worked: int
    hours: Decimal
    per_day: bool
    cap: Decimal

    def amount(self, more: int = 0) -> Decimal:
        """Return the limit when the absences hold ``more`` days whole.

        Returns:
            The limit on the days plus the ``hours``, up to the pay less a
            quota for each day no absence touches.
        """
        limit = self._limit(self.left - more)
        if not self.per_day:
            limit = min(limit + self.hours, self._limit(self.worked))
        return min(limit, self.cap)

    def _limit(self, left: int) -> Decimal:
        paid = paid_quotas(left, per_day=self.per_day)
        return money(deduction_limit(self.pay, self.quota, paid, self.month))


def hours_deducted(
    absences: Iterable[AbsenceEvent], amounts: tuple[Decimal, ...]
) -> Decimal:
    """Return what the absences of hours deduct.

    Args:
        absences: The absences of the month.
        amounts: What each deducts, in the same order.

    Returns:
        The sum of the amounts of the absences without ``working_days``; one
        with ``no_pay_due`` holds its days whole, so the limit counts them.
    """
    pairs = zip(absences, amounts, strict=True)
    hours = (a for e, a in pairs if e.working_days is None and not e.no_pay_due)
    return sum(hours, Decimal(0))
