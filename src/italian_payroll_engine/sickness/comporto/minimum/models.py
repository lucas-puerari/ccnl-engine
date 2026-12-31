"""The statutory treatment the last illness keeps past a summed comporto.

ABI art. 66 c. 3: "per l'ultimo periodo, non può essere praticato un
trattamento meno favorevole di quello stabilito dal R.D.L. 13 novembre
1924, n. 1825", which the Chiarimento a verbale refers to the comporto per
sommatoria and to the pay only, "per il periodo di aspettativa non
retribuita".  R.D.L. 1825/1924 art. 6: "l'impiegato avrà diritto alla
intera retribuzione per il primo mese e alla metà di essa per i successivi
due mesi" up to 10 years of service, "alla intera retribuzione nei primi
due mesi e alla metà di essa per i successivi" four above.
"""

from __future__ import annotations

import itertools
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

__all__ = ["LastPeriodMinimum", "MinimumBand"]

_ONE = Decimal(1)


class MinimumBand(BaseModel):
    """The statutory days of one seniority band.

    Attributes:
        seniority_months_from: Completed months of seniority from which the
            band applies; ``0`` for the first.
        full_days: Days of the illness paid in full.
        reduced_days: Days after them paid at the reduced rate.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    seniority_months_from: int = Field(ge=0)
    full_days: int = Field(ge=1)
    reduced_days: int = Field(ge=0)


class LastPeriodMinimum(BaseModel):
    """The pay the last illness keeps past a summed comporto.

    Attributes:
        reduced_rate: Share of the pay of the reduced days.
        bands: Seniority bands, the first from ``0`` months, increasing.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    reduced_rate: Decimal = Field(ge=Decimal(0), le=Decimal(1))
    bands: tuple[MinimumBand, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def _ordered(self) -> Self:
        starts = [b.seniority_months_from for b in self.bands]
        if starts[0] != 0 or any(b <= a for a, b in itertools.pairwise(starts)):
            msg = f"bands must start at 0 months and increase; got {starts}"
            raise ValueError(msg)
        return self

    def rate(self, months: int, index: int) -> Decimal | None:
        """Return the statutory rate of day ``index`` of the last illness.

        Args:
            months: Completed months of seniority of the worker.
            index: Day of the illness and the relapses it continues, from 1.

        Returns:
            ``1`` within the full days of the band, ``reduced_rate`` within
            the reduced days after them, ``None`` past both.
        """
        band = [b for b in self.bands if b.seniority_months_from <= months][-1]
        if index <= band.full_days:
            return _ONE
        if index <= band.full_days + band.reduced_days:
            return self.reduced_rate
        return None
