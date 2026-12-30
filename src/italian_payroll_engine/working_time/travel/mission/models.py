"""Town rates and day parts of a mission allowance."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class TownRate(BaseModel):
    """Full daily allowance when the destination meets the population floor."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    population_from: int = Field(ge=1)
    amount: Decimal = Field(gt=0)


class MissionDiaria(BaseModel):
    """Town-specific supplements to the standard full-day allowance table."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    larger_town_rates: tuple[TownRate, ...] = ()
    two_thirds_after_hours: Decimal | None = Field(default=None, gt=0)
