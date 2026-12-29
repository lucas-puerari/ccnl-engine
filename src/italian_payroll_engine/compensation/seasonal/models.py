"""The supplement of the fixed-term pay in a seasonal business.

CCNL Pubblici esercizi of 8 February 2018, art. 95 c. 1: "Ferme restando le
condizioni di miglior favore in atto per effetto degli Accordi Integrativi
provinciali, il personale dei Pubblici Esercizi avrà diritto alla
retribuzione maggiorata del: 20 per cento per ingaggio fino ad un mese; 15
per cento per ingaggio fino a due mesi; 8 per cento per ingaggio oltre i due
mesi fino alla fine della stagione."

CCNL Turismo (Federalberghi), arts. 209 and 260 c. 1: "i contratti
integrativi territoriali determinano le quote di maggiorazione della
retribuzione per i lavoratori stagionali".  The CCNL prints no rate: the
employer states the one of its territorial agreement.

CCNL Industria turistica of 14 November 2016 holds both: art. 254 gives the
bands to the pubblici esercizi, arts. 162 and 328 leave the hotels and the
open-air businesses to the territorial agreements.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["SeasonalBand", "SeasonalSupplement"]


class SeasonalBand(BaseModel):
    """The supplement of an engagement up to some months.

    Attributes:
        up_to_months: Longest engagement the band covers, in calendar months
            from the hire to the agreed term, inclusive; ``None`` for any
            longer one.
        rate: Share of the monthly pay added, above 0 and at most 1.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    up_to_months: int | None = Field(default=None, ge=1)
    rate: Decimal = Field(gt=Decimal(0), le=Decimal(1))


class SeasonalSupplement(BaseModel):
    """The supplement a fixed-term worker of a seasonal business is paid.

    With bands, it applies to a ``FixedTerm`` contract when the employer
    chooses ``seasonal`` for the option ``seasonal_business``; the band is
    the one of the engagement from the hire to ``FixedTerm.term_ends_on``.
    Without bands, a seasonal worker is paid
    ``EmployerProfile.seasonal_rate``.

    Attributes:
        bands: The bands, by growing ``up_to_months``, the last open-ended;
            empty when the CCNL leaves the rates to the territorial
            agreements.
        band_subsectors: Sub-sectors the bands are for, the others being
            owed the rate of the territorial agreement; empty when the bands
            are for every sub-sector.
        excluded_subsectors: Sub-sectors the clause does not reach (Pubblici
            esercizi art. 240 c. 3: the stabilimenti balneari).
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    bands: tuple[SeasonalBand, ...] = ()
    band_subsectors: tuple[str, ...] = ()
    excluded_subsectors: tuple[str, ...] = ()
    provenance: RuleProvenance

    def bands_of(self, subsector: str | None) -> tuple[SeasonalBand, ...]:
        """Return the bands of the employer's sub-sector.

        Returns:
            The bands, none when the rate of ``subsector`` is the one of the
            territorial agreement.
        """
        if self.band_subsectors and subsector not in self.band_subsectors:
            return ()
        return self.bands

    @model_validator(mode="after")
    def _ordered(self) -> Self:
        if not self.bands:
            if self.band_subsectors:
                msg = "band_subsectors name the sub-sectors of the seasonal bands"
                raise ValueError(msg)
            return self
        *bounded, last = (b.up_to_months for b in self.bands)
        ceilings = [c for c in bounded if c is not None]
        if (
            last is not None
            or len(ceilings) < len(bounded)
            or ceilings != sorted(set(ceilings))
        ):
            msg = "seasonal bands must grow in months, the last open-ended"
            raise ValueError(msg)
        return self
