"""Limit a caller-stated site allowance during an illness episode."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.sickness.day.rules import SickDaySegment
    from italian_payroll_engine.sickness.integration.models import SicknessRules


def site_allowance_pay(
    paid: tuple[Decimal, Decimal, Decimal],
    segment: SickDaySegment,
    chain: MonthlyPayChain,
    rules: SicknessRules,
    divisor: Decimal,
) -> tuple[Decimal, Decimal, Decimal]:
    """Remove the allowance for sick days after its paid episode-day limit.

    Returns:
        The unchanged shares when no matching monthly allowance was supplied,
        or the shares with the cut taken from employer sick pay only.
    """
    code = rules.site_allowance_code
    limit = rules.site_allowance_paid_days
    if code is None or limit is None:
        return paid
    last = segment.first_index + (segment.last - segment.first).days
    end = min(last, rules.site_allowance_unpaid_until or last)
    days = max(0, end - max(segment.first_index, limit + 1) + 1)
    monthly = sum(
        (value for allowance, value in chain.allowances if allowance.code == code),
        Decimal(0),
    )
    cut = min(money(monthly * days / divisor), paid[1] + paid[2])
    waiting = min(cut, paid[2])
    return paid[0], paid[1] - (cut - waiting), paid[2] - waiting
