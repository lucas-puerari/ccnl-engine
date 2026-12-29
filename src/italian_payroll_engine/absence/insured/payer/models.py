"""What the employer advances of the INAIL indemnity."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

__all__ = ["InjuryAdvanceShare"]


class InjuryAdvanceShare(BaseModel):
    """Share of the INAIL indemnity the employer advances, from a day.

    UNEBA art. 69 advances it "nella misura dell'80%", AIOP-ARIS art. 43 "il
    60% della retribuzione": the whole 60% INAIL pays to the 90th day, 0.80 of
    the 75% it pays from the 91st.  INAIL pays the worker the rest.

    Attributes:
        day_from: Day after the injury day (day 0) from which it holds, until
            the next one.
        share: Share of the indemnity.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    day_from: int = Field(ge=1)
    share: Decimal = Field(gt=Decimal(0), le=Decimal(1))
