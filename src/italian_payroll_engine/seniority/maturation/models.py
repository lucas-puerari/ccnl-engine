"""Configuration of a shared award cycle, normally starting in January."""

from pydantic import BaseModel, ConfigDict, Field


class JanuaryCycle(BaseModel):
    """Fixed cycle reached in the anchor month and every cadence thereafter.

    ``partial_counts_as_step`` applies when the cap is a number of awards
    including the fractional first award, rather than a ceiling on money.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    anchor_year: int = Field(ge=1, le=9999)
    anchor_month: int = Field(default=1, ge=1, le=12)
    partial_counts_as_step: bool = False
