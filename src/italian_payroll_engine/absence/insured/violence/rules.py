"""Which days of the leave INPS pays and which the employer pays.

The days are counted in halves, in order, after ``days_taken_before``: a
whole day is two halves, an hourly day one.  The first 90 days are the
statutory ones INPS pays (art. 24 D.Lgs. 80/2015; circ. 65/2016 par. 1);
the days a CCNL adds (:class:`GenderViolenceRules`) follow them, paid by
the employer: a number of working days, or every day of a number of calendar
months from the first of them.  A whole day that crosses the end of the
statutory days is half of each.  A day past both is refused: no one pays it.

The pay share of an agreed diaria (Commercio, operatori di vendita art. 11) is
the employer's on every day: whether INPS refunds it on its own is not clear
from art. 24 c. 4, which pays the "voci fisse e continuative".
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING, NoReturn

from italian_payroll_engine.absence.insured.violence.inputs import FEATURE
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sickness.window.rules import day_after_months

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

    from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
    from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.absence.insured.violence.inputs import (
        GenderViolenceLeaveEvent,
    )
    from italian_payroll_engine.absence.insured.violence.models import (
        GenderViolenceRules,
    )

__all__ = [
    "DayShare",
    "accrued_profit",
    "agreed_pay",
    "clause_pay",
    "maternity_floor",
    "split_leave",
    "unaccrued_leave",
]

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


def _refuse(
    event: GenderViolenceLeaveEvent, day: date, statutory: int, added: str
) -> NoReturn:
    """Refuse a ``day`` no one pays, naming the days that were counted.

    Raises:
        InvalidInputError: Always.
    """
    msg = (
        f"GenderViolenceLeaveEvent: the leave on {day} is past the "
        f"{statutory} days INPS pays and the {added} the CCNL adds, "
        f"counting {event.days_taken_before} taken before: no one pays it"
    )
    raise InvalidInputError(msg, field="GenderViolenceLeaveEvent.days", feature=FEATURE)


def _check_start(
    event: GenderViolenceLeaveEvent, statutory: int, rules: GenderViolenceRules | None
) -> None:
    """Refuse a leave whose months past the statutory days began before it.

    Raises:
        InvalidInputError: When the CCNL adds months and days of them were
            taken in an earlier event: their first day is not known.
    """
    if rules is None or rules.employer_months is None:
        return
    if event.days_taken_before > statutory:
        field = "GenderViolenceLeaveEvent.days_taken_before"
        msg = (
            f"{field}: the CCNL adds {rules.added} from the first day of leave after "
            f"the {statutory} INPS pays; state every day after them in one event"
        )
        raise InvalidInputError(msg, field=field, feature=FEATURE)


def _counted(event: GenderViolenceLeaveEvent) -> list[tuple[date, Decimal, Decimal]]:
    """Count the days of the leave in order.

    Returns:
        Each day, what it counts (a half by the hour) and the days before it.
    """
    hourly = {item.day for item in event.hours}
    count = event.days_taken_before
    counted: list[tuple[date, Decimal, Decimal]] = []
    for day in event.all_days:
        size = _HALF if day in hourly else Decimal(1)
        counted.append((day, size, count))
        count += size
    return counted


def _added_end(
    counted: list[tuple[date, Decimal, Decimal]],
    limit: Decimal,
    rules: GenderViolenceRules | None,
) -> tuple[Decimal, date | None]:
    """Return where the time the CCNL adds ends.

    Returns:
        The count of days it ends at, without an end for a CCNL that adds
        months, and the day after those months, ``None`` when it adds none or
        the leave does not reach them.
    """
    if rules is None or rules.employer_months is None:
        return limit + (0 if rules is None else rules.employer_days or 0), None
    first = next((day for day, _, before in counted if before >= limit), None)
    until = None if first is None else day_after_months(first, rules.employer_months)
    return Decimal("Infinity"), until


def split_leave(
    event: GenderViolenceLeaveEvent,
    statutory: int,
    rules: GenderViolenceRules | None,
) -> tuple[DayShare, ...]:
    """Return each day of the leave with the part INPS and the employer pay.

    Returns:
        One share per day, in order.  A day past the statutory days and the
        days or the months the CCNL adds is refused by the first run the leave
        touches (:func:`_refuse`).
    """
    _check_start(event, statutory, rules)
    limit = Decimal(statutory)
    counted = _counted(event)
    end, until = _added_end(counted, limit, rules)
    shares: list[DayShare] = []
    for day, size, before in counted:
        inps = max(min(before + size, limit) - before, _ZERO)
        employer = max(min(before + size, end) - max(before, limit), _ZERO)
        if inps + employer < size or (until is not None and day >= until):
            _refuse(event, day, statutory, "0" if rules is None else rules.added)
        shares.append(DayShare(day, size == _HALF, inps, employer))
    return tuple(shares)


def maternity_floor(
    rules: InsuredAbsenceRules | None,
    day: date,
    current_pay: Decimal,
    indemnity: Decimal,
) -> Decimal:
    """Apply the contractual maternity floor without reducing the INPS benefit.

    Returns:
        The employer's positive gross difference, or zero when it is not due.
    """
    if rules is None or rules.violence_maternity_floor is None:
        return _ZERO
    maternity = rules.maternity
    rate = None if maternity is None else maternity.rate_on(day)
    return money(max(_ZERO, (rate or _ZERO) * current_pay - indemnity))


def clause_pay(pay: MonthPay, rules: GenderViolenceRules) -> MonthPay:
    """Return the pay the rate of the CCNL is of.

    Returns:
        ``pay``, or its minimo tabellare alone for a clause ``of_minimum``.
    """
    if not rules.of_minimum:
        return pay
    chain = replace(pay.chain, seniority=_ZERO, allowances=())
    return replace(pay, chain=chain, agreed_share=_ZERO, piecework={})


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


def accrued_profit(
    shares: tuple[DayShare, ...], profit: Mapping[date, Decimal], *, accrues: bool
) -> Decimal:
    """Return the average piecework of the days of the leave, for the TFR base.

    Args:
        shares: The days of leave of the month.
        profit: The average piecework of each day.
        accrues: Whether the days the employer pays accrue the TFR.

    Returns:
        The profit of the days, only the part INPS pays of each when the others
        accrue nothing; unrounded.
    """
    return sum(
        (
            profit.get(share.day, _ZERO)
            * ((share.leave if accrues else share.inps) / share.leave)
            for share in shares
        ),
        _ZERO,
    )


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
