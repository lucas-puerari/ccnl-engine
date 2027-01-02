"""A quattordicesima worth more hours than a month, or less by the headcount.

Alimentari, industria saccarifera, point 16 (PDF p. 215): "una gratifica
speciale nella misura di 226 ore di retribuzione normale", where a month is
174 hours and the second protocol keeps the fixed production premium "nel
limite mensile di 174 ore".  The same CCNL, oleario-margariniero, point 19
(p. 281): 35% of it in a firm of up to 10 employees, 50% from 11 to 40.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.allowance.models import Allowance

__all__ = ["FourteenthHours", "HeadcountMonths", "months_for"]


class FourteenthHours(BaseModel):
    """The hours a quattordicesima is worth, beyond those of a month.

    The minimo, the seniority and the individual elements of the worker are
    paid on all of them; the allowances only when named, the others keep the
    month they pay.

    Attributes:
        hours: Hours of the whole quattordicesima.
        month_hours: Hours of a monthly pay, fewer than ``hours``.
        allowances: Codes of the allowances paid on all the hours too.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hours: Decimal = Field(gt=0)
    month_hours: Decimal = Field(gt=0)
    allowances: tuple[str, ...] = ()
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _longer(self) -> Self:
        if self.hours <= self.month_hours:
            msg = "the hours of the quattordicesima exceed those of a month"
            raise ValueError(msg)
        return self

    def covers(self, allowance: Allowance) -> bool:
        """Return whether ``allowance`` is paid on all the hours.

        Returns:
            True for an individual element and for a code of ``allowances``.
        """
        return allowance.individual or allowance.code in self.allowances

    def raised(self, monthly: Decimal) -> Decimal:
        """Return the pay of all the hours, of an element paid by the month.

        Returns:
            ``monthly`` times ``hours`` over ``month_hours``, not rounded.
        """
        return monthly * self.hours / self.month_hours


class HeadcountMonths(BaseModel):
    """The monthly payments of a year in the firms of a size.

    Attributes:
        up_to: The most employees of the firms, ``None`` for no limit.
        months: The monthly payments (13.35: 35% of a quattordicesima).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    up_to: int | None = Field(default=None, ge=1)
    months: TimeSeries


def months_for(
    bands: tuple[HeadcountMonths, ...], headcount: int | None
) -> TimeSeries | None:
    """Return the monthly payments of a firm of ``headcount`` employees.

    Args:
        bands: The sizes, from the smallest.
        headcount: Employees of the firm, ``None`` when not known.

    Returns:
        Those of the first band that holds the firm; ``None`` without one
        or without a headcount.
    """
    if headcount is None:
        return None
    return next(
        (b.months for b in bands if b.up_to is None or headcount <= b.up_to), None
    )
