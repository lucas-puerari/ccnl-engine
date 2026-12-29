"""The integration of a reduced day that is a share of the integration.

Esercizi cinematografici art. 64: from day 181 the employer pays "il 50%
della integrazione datoriale": half of what tops the insurer up to the
full pay, not half of the pay
(:attr:`~italian_payroll_engine.sickness.integration.models.SicknessRules.rate_of_integration`).
The share is read back from the day's rates, ``worker = inps + share x
(full - inps)``, and applied to the money: the full pay less the insurer's
share, grossed up on a net basis.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.rules import SickDaySegment
    from italian_payroll_engine.sickness.integration.models import SicknessRules

__all__ = ["reduced_integration"]

_ZERO = Decimal(0)


def reduced_integration(
    segment: SickDaySegment, sick: SicknessRules, base: Decimal, insurer: Decimal
) -> Decimal | None:
    """Return the integration of a reduced segment, a share of the gap.

    Returns:
        The share times the full pay of ``base`` less ``insurer``, not
        below zero; ``None`` when the CCNL rates are of the pay or the
        segment is paid in full.
    """
    if not sick.rate_of_integration:
        return None
    full = sick.full_pay_integration_rate
    if segment.worker_rate >= full or segment.inps_rate >= full:
        return None
    part = (segment.worker_rate - segment.inps_rate) / (full - segment.inps_rate)
    return money(part * max(_ZERO, base * full - insurer))
