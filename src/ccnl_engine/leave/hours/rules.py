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

__all__ = ["days_gap", "hours_credited", "hours_left"]

_ZERO = Decimal(0)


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


def days_gap(
    days: Decimal, held: Decimal, ratio: Decimal, *, own_year: bool
) -> Decimal:
    """Return the days of pay ``days`` of leave are worth on top of themselves.

    Args:
        days: Days of leave paid.
        held: Their weight.
        ratio: Part-time ratio they are paid at.
        own_year: Whether they matured in the calendar year of the payment.

    Returns:
        The difference in days at ``ratio``, below zero for days matured at
        fewer hours.  The clause is for the "relativo anno solare": days of an
        earlier year are never worth less than the pay in force.
    """
    gap = held / ratio - days
    return gap if own_year else max(gap, _ZERO)
