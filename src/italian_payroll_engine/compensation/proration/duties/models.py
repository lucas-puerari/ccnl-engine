"""The pay of the hours of a month worked on the duties of a higher level."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.allowance.hourly.rules import (
    pay_hourly_allowances,
)

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.compensation.allowance.models import Allowance
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain

__all__ = ["LevelPay"]


@dataclass(frozen=True)
class LevelPay:
    """Hours of the month paid at another level, with the pay of that level.

    Attributes:
        level_code: Level of the duties.
        hours: Ordinary hours worked on them.
        chain: Monthly pay chain of the level, at the hours of the contract.
        divisor: Hours that chain is of: the divisor of the level (Edilizia
            ANCE: 173, 208 for the discontinui), times the part-time ratio.
        in_cents: Allowances whose hour, with that of the base, is in cents.
    """

    level_code: str
    hours: Decimal
    chain: MonthlyPayChain
    divisor: Decimal
    in_cents: tuple[str, ...] | None = None

    def added_to(self, own: MonthlyPayChain, day: date) -> MonthlyPayChain:
        """Return ``own``, the pay of the other hours, with these hours added.

        Each component of the level is paid on its hours, rounded once, as on
        a payslip that gives the hours of each level a line of their own.

        Returns:
            The chain of all the hours.
        """
        paid = pay_hourly_allowances(
            self.chain.prorated(self.hours, self.divisor, in_cents=self.in_cents),
            self.hours,
            day,
        )
        found: dict[str, tuple[Allowance, Decimal]] = {}
        for allowance, value in (*own.allowances, *paid.allowances):
            first, before = found.get(allowance.code, (allowance, value * 0))
            found[allowance.code] = (first, before + value)
        return replace(
            own,
            base=own.base + paid.base,
            seniority=own.seniority + paid.seniority,
            allowances=tuple(found.values()),
        )
