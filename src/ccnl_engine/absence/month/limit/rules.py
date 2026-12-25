"""The most the unpaid absences of a month deduct, of days and of hours.

The limit on the days (:func:`~ccnl_engine.absence.month.rules.deduction_limit`)
counts a day short of some hours as worked.  Those hours come on top of it at
the hourly quota (Logistica art. 61 c. 3, 1/168 each): the rest of the day is
paid as they leave it.  A day no absence touches is worked whole and keeps its
own quota all the same: 176 hours are more than 168, and would leave it
nothing.  The other reading deducts every hour, up to the pay.  Hours that the
dates of their absence cannot hold (168 stated on one day) do not tell which
days were worked: they have only the pay as a limit.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.month.rules import deduction_limit, paid_quotas
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from ccnl_engine.absence.inputs import AbsenceEvent

__all__ = ["MonthLimit", "hours_deducted", "touched"]

#: Most hours of absence one date can stand for: past them the dates stated
#: are not those of the hours.  A bound of the engine, above any shift.
_DAY_HOURS = 12


@dataclass(frozen=True)
class MonthLimit:
    """The limit of the absences of one month.

    Attributes:
        pay: Pay of the month the quotas divide.
        quota: Pay of one payable day.
        month: Payable days of the employed span of the month, in days of the
            worker when his hours are known.
        left: Payable days no absence holds whole; the hours worked in days for
            a CCNL that deducts by the hour.
        worked: Payable days no absence touches; there ``left`` again.
        hours: What the absences of hours deduct; there 0, ``left`` has them.
        per_day: Whether a clause deducts one quota for each day of absence:
            the month keeps one quota, whatever the hours.
        cap: Pay of the run, which no deduction exceeds.
        one: The day ``per_day`` leaves, in days of ``quota``: a day of eight
            hours is two of a month that ends at four.
        out: Payable days out of the employment the pay has lost already, in
            days of ``quota``.
    """

    pay: Decimal
    quota: Decimal
    month: Decimal | int
    left: Decimal | int
    worked: Decimal | int
    hours: Decimal
    per_day: bool
    cap: Decimal
    one: Decimal | int = 1
    out: Decimal | int = 0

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

    def _limit(self, left: Decimal | int) -> Decimal:
        paid = paid_quotas(left, per_day=self.per_day, one=self.one)
        limit = deduction_limit(self.pay, self.quota, paid, self.month, self.out)
        return money(limit)


def touched(
    absences: Iterable[AbsenceEvent], absent: frozenset[date], month: Iterable[date]
) -> frozenset[date]:
    """Return the days of the month an absence may have taken hours of.

    Args:
        absences: The absences of the month.
        absent: The days the absences hold whole.
        month: The days of the employed span of the month.

    Returns:
        The days absent and the dates of the absences; every day of the
        month when an absence of hours has more than its dates can hold.
    """
    days = set(absent)
    for event in absences:
        in_days = event.working_days is not None or event.no_pay_due
        if not in_days and event.hours > _DAY_HOURS * len(event.days):
            return frozenset(month)
        days.update(event.days)
    return frozenset(days)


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
