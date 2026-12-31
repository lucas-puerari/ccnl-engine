"""Dated ordinary wage-support bands and general guarantee comparator."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

_Positive = Annotated[Decimal, Field(gt=0)]


class SupportBand(BaseModel):
    """An upper wage threshold and its monthly benefit ceiling."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    maximum: _Positive
    below: _Positive | None = None
    through: _Positive | None = None

    def covers(self, wage: Decimal) -> bool:
        """Check the band's upper bound.

        Returns:
            Whether the wage is within the stated bound.
        """
        return (self.below is None or wage < self.below) and (
            self.through is None or wage <= self.through
        )


class SupportLimits(BaseModel):
    """Published ceilings for a finite validity period, in ascending order."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    valid_from: date
    valid_until: date
    bands: tuple[SupportBand, ...]
    default_maximum: _Positive
    general_maximum: _Positive
    provenance: RuleProvenance

    def maximum(self, wage: Decimal) -> Decimal:
        """Select the monthly ceiling for a reference wage.

        Returns:
            The first eligible band ceiling, or the ceiling above all bands.
        """
        return next(
            (band.maximum for band in self.bands if band.covers(wage)),
            self.default_maximum,
        )


class WageSupportRules(BaseModel):
    """The fund replacement rate with its dated limits and statutory floor."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: Decimal = Field(gt=0, le=1)
    limits: tuple[SupportLimits, ...] = Field(min_length=1)
    provenance: RuleProvenance

    def limits_at(self, day: date) -> SupportLimits | None:
        """Select the limits in force on the claim date.

        Returns:
            The published limits or ``None`` without extrapolating.
        """
        return next(
            (row for row in self.limits if row.valid_from <= day < row.valid_until),
            None,
        )
