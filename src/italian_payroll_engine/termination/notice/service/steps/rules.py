"""Annual increments on a base notice and fractions of that notice."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.band.models import NoticeBand

__all__ = ["AnnualNoticeSteps", "stepped_notice"]

_MONTH_DAYS = 30


class AnnualNoticeSteps(BaseModel):
    """Extra notice days for each year of service above a threshold.

    Attributes:
        after_months: Service excluded before counting additional years.
        days_per_year: Calendar days added for each additional year.
        rounding_months: Months of a partial year that count as a full year.
            Twelve counts only completed years; six includes the half year.
        cap_months: Maximum addition, stated in calendar months.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    after_months: int = Field(ge=0)
    days_per_year: int = Field(ge=1)
    rounding_months: int = Field(default=12, ge=1, le=12)
    cap_months: int = Field(ge=1)

    def addition(self, service_months: int) -> tuple[int, int]:
        """Calculate the annual increment for the completed service months.

        Returns:
            Additional months and days, in months only at the cap.
        """
        excess = max(service_months - self.after_months, 0)
        years = (excess + 12 - self.rounding_months) // 12
        days = years * self.days_per_year
        if days >= self.cap_months * _MONTH_DAYS:
            return self.cap_months, 0
        return 0, days


def stepped_notice(
    band: NoticeBand, service_months: int, *, round_up: bool
) -> NoticeBand:
    """Resolve increments, then divide the term using a 30-day residual month.

    Keep whole calendar months. Round any remaining fractional day up for
    notice owed to the worker or down for notice owed by the worker.

    Returns:
        The band with its calendar term resolved, or the unchanged band.
    """
    steps, divisor = band.annual_steps, band.notice_divisor
    if steps is None and divisor == 1:
        return band
    months, days = band.months, band.days
    if steps is not None:
        extra_months, extra_days = steps.addition(service_months)
        months += extra_months
        days += extra_days
    months, residual = divmod(months, divisor)
    numerator = residual * _MONTH_DAYS + days
    days = (numerator + (divisor - 1 if round_up else 0)) // divisor
    return band.model_copy(
        update={
            "months": months,
            "days": days,
            "annual_steps": None,
            "notice_divisor": 1,
        }
    )
