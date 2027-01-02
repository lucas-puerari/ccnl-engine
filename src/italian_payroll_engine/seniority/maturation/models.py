"""Configuration of a common January award cycle."""

from pydantic import BaseModel, ConfigDict, Field


class JanuaryCycle(BaseModel):
    """Fixed cycle reached in January of the anchor year and every cadence.

    ``partial_counts_as_step`` applies when the cap is a number of awards
    including the fractional first award, rather than a ceiling on money.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    anchor_year: int = Field(ge=1, le=9999)
    partial_counts_as_step: bool = False
