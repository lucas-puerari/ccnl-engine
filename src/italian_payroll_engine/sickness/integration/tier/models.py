"""A month-gated integration tier of the sick pay (ARAN areas, ANAS)."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.sickness.window.rules import day_after_months

__all__ = ["SicknessTier"]

_MONTH_DAYS = 30


class SicknessTier(BaseModel):
    """One month-gated sick-pay integration tier.

    When the total sick days in the episode fall within
    ``[month_from, month_until)`` months of 30 days, the
    ``integration_rate`` applies instead of ``full_pay_integration_rate``.
    Tiers are evaluated in descending order of ``month_from``; the first
    matching tier wins.  Use :attr:`SicknessRules.full_pay_integration_rate`
    as the flat fallback when no tier matches or when cumulative context is
    not available.

    Attributes:
        month_from: First month (1-indexed) in which this tier applies.
        month_until: First month in which this tier no longer applies
            (exclusive upper bound).  ``None`` means open-ended.
        integration_rate: Target fraction of gross daily pay for this tier.
        calendar_months: Whether the months of one unbroken sickness are those
            of the calendar, from its first day (Terme art. 44: "fino a sei
            mesi").  The days of a relapse add up to months of 30 days.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    month_from: int = Field(ge=1)
    month_until: int | None = Field(default=None, ge=2)
    integration_rate: Decimal = Field(ge=Decimal(0), le=Decimal(1))
    calendar_months: bool = False

    def holds(self, index: int, started_on: date | None) -> bool:
        """Tell whether the tier applies on day ``index`` of a sickness.

        Args:
            index: Day of the sickness, 1 for the first one.
            started_on: First day of an unbroken sickness, ``None`` when the
                days of several episodes add up.

        Returns:
            Whether the day is in the months of the tier.
        """
        if self.calendar_months and started_on is not None:
            day = started_on + timedelta(days=index - 1)
            until = self.month_until
            return day_after_months(started_on, self.month_from - 1) <= day and (
                until is None or day < day_after_months(started_on, until - 1)
            )
        month = (index - 1) // _MONTH_DAYS + 1
        return self.month_from <= month and (
            self.month_until is None or month < self.month_until
        )
