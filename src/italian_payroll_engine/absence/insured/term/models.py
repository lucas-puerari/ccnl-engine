"""The days a CCNL tops the injury of a fixed-term worker up."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

__all__ = ["FixedTermInjury"]


class FixedTermInjury(BaseModel):
    """The part of the top-up of the permanent workers a fixed-term one has.

    Operai florovivaisti art. 62: "a partire dal trentunesimo giorno dalla data
    di assunzione e per la durata di quarantacinque giornate in un anno, alla
    medesima indennità giornaliera".

    Attributes:
        from_day: First day of the employment with it, the hiring day being 1.
        annual_max_days: Days of a year it lasts.
        continuous_work_days: Required certified streak before the injury.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    from_day: int = Field(ge=1)
    annual_max_days: int = Field(ge=1)
    continuous_work_days: int = Field(default=0, ge=0)
