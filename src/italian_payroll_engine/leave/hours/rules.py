"""Days of leave weighed by the hours of the months they matured in.

A balance counted in days says how many are left, not at which hours they
matured.  Under a clause as art. 56 c. 22 of the Logistica it keeps a second
figure, the days left each times the part-time ratio of its month: 22 days
matured half the year at full time and half at 20 hours of 40 weigh 16.5.
Paid to a worker now at half time they are 33 of his days, 16.5 of a full-time
one.  The number of days off does not change, only what each is worth.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import require_decimal

if TYPE_CHECKING:
    from italian_payroll_engine.leave.balance.models import LeaveBalance

HoursLots = tuple[tuple[Decimal, Decimal | None], ...]

__all__ = ["days_gap", "hours_credited", "hours_left"]

_ZERO = Decimal(0)
_ONE = Decimal(1)
_TOLERANCE = Decimal("1e-20")


def check_hours_lots(balance: LeaveBalance) -> None:
    """Validate the ordered portions of the unspent ferie balance.

    Raises:
        InvalidInputError: When a ratio or the total is out of bounds.
    """
    field = "LeaveBalance.hours_lots"
    total = _ZERO
    for days, ratio in balance.hours_lots or ():
        require_decimal(days, field, feature="leave", positive=True)
        require_decimal(ratio, field, feature="leave", positive=True, optional=True)
        if ratio is not None and ratio > 1:
            msg = "the working-time ratio cannot exceed one"
            raise InvalidInputError(msg, field=field, feature="leave")
        total += days
    residual = balance.accrued_twelfths - balance.taken_twelfths
    if total - max(residual, _ZERO) > _TOLERANCE:
        msg = "working-time portions exceed the remaining leave"
        raise InvalidInputError(msg, field=field, feature="leave")


def hours_lots(balance: LeaveBalance) -> HoursLots:
    """Return the unspent portions, filling any unlabelled remainder.

    Returns:
        Oldest portions first, converting a legacy weighted balance to a
        single portion at its mean ratio, or leaving its ratio unknown.
    """
    days = balance.residual_twelfths
    if days <= 0:
        return ()
    if not balance.hours_lots:
        held = balance.hours_twelfths
        return ((days, None if held is None else min(held / days, _ONE)),)
    rest = days - sum((size for size, _ in balance.hours_lots), _ZERO)
    if rest > _TOLERANCE:
        return (*balance.hours_lots, (rest, None))
    return balance.hours_lots


def split_hours(lots: HoursLots, used: Decimal) -> tuple[HoursLots, HoursLots]:
    """Split portions for an oldest-first debit.

    Returns:
        The consumed and remaining portions, in order.
    """
    taken, kept = [], []
    for days, ratio in lots:
        count = min(days, used)
        if count:
            taken.append((count, ratio))
        if days > count:
            kept.append((days - count, ratio))
        used -= count
    return tuple(taken), tuple(kept)


def credited_hours(
    balance: LeaveBalance, credited: Decimal, ratio: Decimal | None
) -> HoursLots | None:
    """Apply a credit or a reversal to a ferie balance.

    Returns:
        The lots left, after covering advances or reversing newest first.
    """
    if ratio is None:
        return balance.hours_lots
    lots = hours_lots(balance)
    residual = balance.residual_twelfths
    if credited < 0:
        return split_hours(lots, max(residual + credited, _ZERO))[0]
    left = min(credited, max(residual + credited, _ZERO))
    if not left:
        return lots
    if lots and lots[-1][1] == ratio:
        return (*lots[:-1], (lots[-1][0] + left, ratio))
    return (*lots, (left, ratio))


def hours_credited(
    residual: Decimal,
    held: Decimal | None,
    credited: Decimal,
    ratio: Decimal | None,
) -> Decimal | None:
    """Return the weight of a balance after a month credits it.

    Args:
        residual: Days left before the credit, negative when overdrawn.
        held: Their weight, ``None`` when not kept.
        credited: Days the month credits.
        ratio: Part-time ratio of the month, ``None`` when it is not kept.

    Returns:
        ``held`` and the days credited at ``ratio``, less those that cover an
        advance: they were paid when taken, at the hours of that day.  ``None``
        when either is not kept.
    """
    if held is None or ratio is None:
        return None
    left = min(credited, max(residual + credited, _ZERO))
    return held + left * ratio


def hours_left(
    residual: Decimal, held: Decimal | None, used: Decimal
) -> Decimal | None:
    """Return the weight of the days left once ``used`` are taken.

    Returns:
        ``held`` in proportion to the days left, zero without any: the days
        taken have the mean hours of the balance.  ``None`` when not kept.
    """
    if held is None:
        return None
    if used >= residual:
        return _ZERO
    return held * (residual - used) / residual


def days_gap(days: Decimal, held: Decimal, ratio: Decimal, *, floored: bool) -> Decimal:
    """Return the days of pay ``days`` of leave are worth on top of themselves.

    Args:
        days: Days of leave paid.
        held: Their weight.
        ratio: Part-time ratio they are paid at.
        floored: Whether they are never worth less than the pay in force
            (:meth:`~italian_payroll_engine.leave.hours.models.PeriodHours.floors`).

    Returns:
        The difference in days at ``ratio``, below zero for days matured at
        fewer hours unless ``floored``.
    """
    gap = held / ratio - days
    return max(gap, _ZERO) if floored else gap
