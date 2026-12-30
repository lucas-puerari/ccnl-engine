"""Scale cash allowances with the certified duration of desk duty."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain


class DutyIncrease(BaseModel):
    """Proportional increase above the threshold, plus a further overtime tier."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    threshold: Decimal = Field(gt=0)
    cap: Decimal = Field(gt=0)
    further_increase: Decimal = Field(ge=0)

    def factor(self, hours: Decimal) -> Decimal:
        """Return the multiplier for desk hours, not the scheduled shift.

        At 5.5 hours, (5.5 - 5) / 5 = 10%: EUR 126.62 becomes EUR 139.28.
        At 6 hours it is EUR 151.94; above 6 it is 126.62 x 1.20 x 1.14
        = EUR 173.22. The further tier starts strictly above the cap point.

        Returns:
            The factor to apply to the unadjusted allowance.
        """
        share = max(Decimal(0), (hours - self.threshold) / self.threshold)
        multiplier = 1 + min(share, self.cap)
        return (
            multiplier * (1 + self.further_increase) if share > self.cap else multiplier
        )


def increase_monthly_duty(
    chain: MonthlyPayChain, days: tuple[tuple[Decimal, Decimal], ...] | None
) -> MonthlyPayChain:
    """Use the mean multiplier of positive desk days for a continuing role.

    Without durations the stated fixed role still certifies its own rate.
    Equal numbers of 5- and 6-hour desk days average 1.10: EUR 139.28 on
    EUR 126.62. Days with no desk work do not certify a duty duration.

    Returns:
        The chain with eligible allowances adjusted.
    """
    hours = tuple(desk for desk, _ in days or () if desk > 0)
    if not hours:
        return chain
    earnings = []
    for allowance, value in chain.allowances:
        increase = allowance.duty_increase
        adjusted = (
            value
            if increase is None
            else money(value * sum(map(increase.factor, hours)) / len(hours))
        )
        earnings.append((allowance, adjusted))
    return replace(chain, allowances=tuple(earnings))
