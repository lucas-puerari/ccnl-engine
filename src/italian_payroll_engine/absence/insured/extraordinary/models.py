"""The INPS indemnity of the extraordinary leave and its yearly ceilings."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["ExtraordinaryLeaveRates", "YearCeiling"]


class YearCeiling(BaseModel):
    """The most a leave pays in a year, or a day of it.

    Attributes:
        year: The calendar year.
        amount: The maximum.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    year: int
    amount: Decimal = Field(gt=Decimal(0))


class ExtraordinaryLeaveRates(BaseModel):
    """INPS indemnity of the extraordinary leave (art. 42 c. 5 D.Lgs. 151/2001).

    Attributes:
        daily_ceilings: The daily maximum of each year INPS published.
        yearly_totals: The ceiling of each year of the indemnity and its
            contributions together, for the public administrations.
        provenance: Source of the measures.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    daily_ceilings: tuple[YearCeiling, ...]
    yearly_totals: tuple[YearCeiling, ...] = ()
    provenance: RuleProvenance

    def ceiling(self, year: int) -> Decimal | None:
        """Return the daily maximum of ``year``.

        Returns:
            The maximum, ``None`` for a year the bundle does not list.
        """
        return next((c.amount for c in self.daily_ceilings if c.year == year), None)

    def yearly_total(self, year: int) -> Decimal | None:
        """Return the ceiling of ``year``, contributions included.

        Returns:
            The ceiling, ``None`` for a year the bundle does not list.
        """
        return next((c.amount for c in self.yearly_totals if c.year == year), None)
