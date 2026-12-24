"""Which days of the leave INPS pays and which the employer pays.

The days are counted in halves, in order, after ``days_taken_before``: a
whole day is two halves, an hourly day one.  The first 90 days are the
statutory ones INPS pays (art. 24 D.Lgs. 80/2015; circ. 65/2016 par. 1);
the days a CCNL adds (:class:`GenderViolenceRules`) follow them, paid by
the employer.  A whole day that crosses the end of the statutory days is
half of each.  A day past both is refused: no one pays it.

The pay share of an agreed diaria (Commercio, operatori di vendita art. 11) is
the employer's on every day: whether INPS refunds it on its own is not clear
from art. 24 c. 4, which pays the "voci fisse e continuative".
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.violence.inputs import FEATURE
from ccnl_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.absence.insured.hours.inputs import LeaveHours
    from ccnl_engine.absence.insured.rules import MonthPay
    from ccnl_engine.absence.insured.violence.inputs import GenderViolenceLeaveEvent
    from ccnl_engine.absence.insured.violence.models import GenderViolenceRules

__all__ = ["DayShare", "agreed_pay", "split_leave", "unaccrued_leave"]

_ZERO = Decimal(0)
_HALF = Decimal("0.5")


@dataclass(frozen=True)
class DayShare:
    """The part of a day of leave INPS pays and the part the employer pays.

    Attributes:
        day: The day.
        hourly: Whether the day is taken by the hour.
        inps: Days of leave INPS pays on it: 1, 0.5 or 0.
        employer: Days of leave the employer pays on it.
    """

    day: date
    hourly: bool
    inps: Decimal
    employer: Decimal

    @property
    def leave(self) -> Decimal:
        """Days of leave the day counts: 1 whole, 0.5 by the hour."""
        return self.inps + self.employer


def split_leave(
    event: GenderViolenceLeaveEvent,
    statutory: int,
    rules: GenderViolenceRules | None,
) -> tuple[DayShare, ...]:
    """Return each day of the leave with the part INPS and the employer pay.

    Returns:
        One share per day, in order.

    Raises:
        InvalidInputError: When a day is past the statutory days and the
            days the CCNL adds: the first run the leave touches refuses it.
    """
    limit = Decimal(statutory)
    added = Decimal(0 if rules is None else rules.employer_days)
    hourly = {item.day for item in event.hours}
    count = event.days_taken_before
    shares: list[DayShare] = []
    for day in event.all_days:
        size = _HALF if day in hourly else Decimal(1)
        inps = max(min(count + size, limit) - count, _ZERO)
        employer = max(min(count + size, limit + added) - max(count, limit), _ZERO)
        if inps + employer < size:
            msg = (
                f"GenderViolenceLeaveEvent: the leave on {day} is past the "
                f"{statutory} days INPS pays and the {added} the CCNL adds, "
                f"counting {event.days_taken_before} taken before: no one pays it"
            )
            raise InvalidInputError(
                msg, field="GenderViolenceLeaveEvent.days", feature=FEATURE
            )
        shares.append(DayShare(day, day in hourly, inps, employer))
        count += size
    return tuple(shares)


def agreed_pay(
    shares: tuple[DayShare, ...],
    hours: tuple[LeaveHours, ...],
    pay: MonthPay,
    monthly_hours: Decimal,
    employer_rate: Decimal,
) -> Decimal:
    """Return the pay share of an agreed diaria of the days of the leave.

    Args:
        shares: The days of leave of the month.
        hours: The hours of the days taken by the hour.
        pay: The pay of the month, with the monthly agreed share.
        monthly_hours: Hours the monthly pay of the worker is of.
        employer_rate: Rate of the pay of the days a CCNL adds.

    Returns:
        The monthly share over the CCNL divisor for each whole day and over
        ``monthly_hours`` for each hour, never more than the month: whole on
        the days INPS pays, at ``employer_rate`` on the others; unrounded.
    """
    taken = {item.day: item.hours for item in hours}
    month = _ZERO
    for share in shares:
        part = (
            taken[share.day] / monthly_hours
            if share.hourly
            else pay.deducted(share.day, share.day)[0] / pay.quota.divisor
        )
        month += part * (share.inps + share.employer * employer_rate) / share.leave
    return pay.agreed_share * min(month, Decimal(1))


def unaccrued_leave(
    event: GenderViolenceLeaveEvent,
    statutory: int,
    rules: GenderViolenceRules | None,
) -> frozenset[date]:
    """Return the days of the leave that accrue nothing.

    Returns:
        The days the employer alone pays, when the CCNL keeps them out of the
        ferie, the extra months and the TFR; none otherwise.
    """
    if rules is None or not rules.no_accrual:
        return frozenset()
    shares = split_leave(event, statutory, rules)
    return frozenset(s.day for s in shares if s.employer and not s.inps)
