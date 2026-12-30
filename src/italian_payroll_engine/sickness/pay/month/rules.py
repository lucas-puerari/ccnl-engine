"""The units of the monthly pay the sick days of a run count, and their pay."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain

__all__ = ["month_quota", "segment_adjustments", "within_month"]

_ZERO = Decimal(0)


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


def segment_adjustments(
    bases: tuple[Decimal, ...], pay: MonthPay | None
) -> tuple[Decimal, ...]:
    """Reconcile the deduction from the end of the part, not the insurer basis.

    Returns:
        One adjustment per segment. Any excess is removed from the last
        quotas first; any shortfall goes to the last segment with a quota,
        or to the final segment of a calendar-only part.
    """
    adjustments = [_ZERO] * len(bases)
    if pay is None or not bases:
        return tuple(adjustments)
    quota = sum(bases, _ZERO)
    delta = pay.bounded(quota) - quota
    if delta >= _ZERO:
        last = max((i for i, base in enumerate(bases) if base), default=len(bases) - 1)
        adjustments[last] = delta
    else:
        for i in reversed(range(len(bases))):
            adjustments[i] = max(delta, -bases[i])
            delta -= adjustments[i]
    return tuple(adjustments)
