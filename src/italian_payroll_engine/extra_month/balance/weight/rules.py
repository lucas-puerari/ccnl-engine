"""The weight of the ratei of a window already liquidated.

A rateo liquidated before the extra month is paid takes its own weight out
of the window: the ratei left keep the weight left, so liquidated plus left
keep the weight matured (review M14).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow

__all__ = ["liquidated_weight", "net_scale"]

_ZERO = Decimal(0)


def liquidated_weight(window: ExtraMonthWindow, paid: Decimal) -> Decimal | None:
    """Return the weight of the ratei of ``window`` already liquidated.

    Args:
        window: The window.
        paid: The part-time ratio of the run that pays the rest.

    Returns:
        ``liquidated_weighted``; else, for ratei liquidated out of those of
        unknown weight, their number at ``paid``; ``None`` otherwise (the
        average weight of the window).
    """
    if not window.liquidated:
        return None
    if window.liquidated_weighted is not None:
        return window.liquidated_weighted
    if window.unweighted >= window.liquidated:
        return window.liquidated * paid
    return None


def net_scale(
    scale: Decimal, matured: Decimal, window: ExtraMonthWindow | None, paid: Decimal
) -> Decimal:
    """Return ``scale``, over ``matured`` ratei, over the ratei left to pay.

    The weight of the ratei liquidated comes out of the weight of the window
    with them, not at the average: liquidated plus left keep the weight
    matured.

    Returns:
        ``(scale * matured * paid - liquidated weight) / ((matured -
        liquidated) * paid)``; ``scale`` without a liquidated weight, hours
        or ratei left.
    """
    if window is None:
        return scale
    weight = liquidated_weight(window, paid)
    left = matured - window.liquidated
    if weight is None or not paid or left <= 0:
        return scale
    return max(scale * matured * paid - weight, _ZERO) / (left * paid)
