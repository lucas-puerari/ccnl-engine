"""Band of a CCNL injury integration, beginning on a counted day."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class InjuryIntegrationBand(BaseModel):
    """Share of the pay the CCNL tops the INAIL indemnity up to, from a day.

    ``day_from`` counts from the injury day (day 0); ``rate`` holds until the
    next band, ``0`` ending the top-up.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    day_from: int = Field(ge=1)
    rate: Decimal = Field(ge=Decimal(0), le=Decimal(1))


class InjurySeniorityBands(BaseModel):
    """The top-up bands of the workers of one seniority band.

    Chimica art. 40 C: "intera retribuzione netta per tre mesi e alla metà
    di essa per successivi cinque mesi" up to three years of service, four
    and six up to six, five and seven over; a work injury is counted apart
    from the sickness ("non sono cumulabili").

    Attributes:
        seniority_months_from: Completed months of seniority from which the
            bands apply; ``0`` for the first.
        bands: The top-up by day of the injury, the last ``0`` ending it.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    seniority_months_from: int = Field(ge=0)
    bands: tuple[InjuryIntegrationBand, ...] = Field(min_length=1)


def seniority_band(
    bands: tuple[InjurySeniorityBands, ...], months: int | None
) -> InjurySeniorityBands:
    """Return the band of a seniority of ``months``, the first when unknown.

    Returns:
        The last band whose start is at most ``months``.
    """
    return [b for b in bands if b.seniority_months_from <= (months or 0)][-1]
