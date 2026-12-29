"""The units of the monthly pay the sick days of a run count, and their pay."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.compensation.element.types import MonthlyPayChain

__all__ = ["month_quota", "within_month"]


def month_quota(chain: MonthlyPayChain, units: Decimal, divisor: Decimal) -> Decimal:
    """Return the pay of ``units`` of the ``divisor`` units of ``chain``.

    Returns:
        The prorated base, seniority and allowances, each rounded once.
    """
    part = chain.prorated(units, divisor)
    return part.base + part.seniority + part.absence_total


def within_month(
    units: tuple[Decimal, ...], counted: Decimal, divisor: Decimal
) -> tuple[Decimal, ...]:
    """Clip the deducted units so the month never counts more than ``divisor``.

    Episodes of the same month are counted from their own first day, so
    their units can add up to more than a monthly pay (27 working days of a
    ``by_26`` month).  The units past what is left of the month after the
    ``counted`` units of earlier episodes are dropped.

    Returns:
        One unit count per segment, in segment order.
    """
    left = divisor - counted
    clipped: list[Decimal] = []
    for unit in units:
        kept = min(unit, left)
        left -= kept
        clipped.append(kept)
    return tuple(clipped)
