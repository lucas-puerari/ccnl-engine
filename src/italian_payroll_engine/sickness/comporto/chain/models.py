"""The limits of a comporto counted over a chain of illnesses.

ANIA art. 44 (ipotesi di intesa of 13 May 2026): the comporto of the
serious illnesses "In caso di svolgimento di terapie c.d. salvavita [...] si
incrementano ulteriormente di due mesi"; for those illnesses "sono escluse
dal computo [...] le assenze dovute a ricoveri di durata superiore a 7
giorni continuativi (compreso il day hospital) e sino ad un massimo di 150
giorni complessivi", beside the stays over 15 days up to 120 of every
illness; "Per l'intera durata dei periodi suindicati sarà corrisposto un
importo pari all'intera retribuzione".  The apprenticeship rules of the
CCNL (art. 6) keep the job of an apprentice "per un periodo complessivo di
assenza a tali titoli pari a sei mesi per i rapporti di apprendistato di
tre anni, a quattro mesi per quelli di due anni e a due mesi per quelli di
un anno".
"""

from __future__ import annotations

import itertools
from datetime import date
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.sickness.comporto.models import HospitalComportoRule

__all__ = ["ApprenticeComporto", "ChainComporto"]


class ApprenticeComporto(BaseModel):
    """The comporto of the apprentices of a programme longer than some months.

    Attributes:
        programme_months_over: The programme is longer than these months.
        comporto_days: Calendar days of sickness the job is kept for.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    programme_months_over: int = Field(ge=0)
    comporto_days: int = Field(ge=1)


class ChainComporto(BaseModel):
    """What a comporto over the chain adds to the bands of the cumulation.

    Attributes:
        pay_over_comporto: Whether the full-pay days are counted like the
            comporto, without the hospital stays it leaves out and within
            its window, so the pay follows the job keeping.
        pay_per_episode: Whether the full-pay days start anew with each
            episode while the comporto sums the chain (D.P.R. 3/1957 art.
            70: the periods "si sommano, agli effetti della determinazione
            del limite massimo di durata", the pay of art. 68 "per i primi
            dodici mesi" of each aspettativa).
        therapy_days: Days added to the comporto and the full pay of a
            serious illness treated with life-saving therapies
            (``SicknessEpisode.serious_illness_kind`` of
            ``certified_related_life_saving_therapy``); ``None`` for none.
        serious_hospital: Hospital stays left out of the comporto of a
            serious illness besides those of every illness, if any.
        serious_from: First day of ``therapy_days`` and ``serious_hospital``:
            an episode that ends before it, or a day before it, takes
            neither; ``None`` for always.
        apprentice: The comporto of the apprentices by the length of the
            programme, in increasing length; an unstated length takes the
            longest.  Empty when the bands hold for the apprentices too.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    pay_over_comporto: bool = False
    pay_per_episode: bool = False
    therapy_days: int | None = Field(default=None, ge=1)
    serious_hospital: HospitalComportoRule | None = None
    serious_from: date | None = None
    apprentice: tuple[ApprenticeComporto, ...] = ()

    @model_validator(mode="after")
    def _increasing(self) -> Self:
        months = [a.programme_months_over for a in self.apprentice]
        if any(b <= a for a, b in itertools.pairwise(months)):
            msg = f"apprentice comporti must increase in length; got {months}"
            raise ValueError(msg)
        return self

    def apprentice_days(self, programme_months: int | None) -> int | None:
        """Return the comporto of an apprentice of ``programme_months``.

        Returns:
            The days of the longest programme the length exceeds, of the
            longest of all when the length is unstated; ``None`` without
            apprentice comporti or for a programme no entry holds.
        """
        if not self.apprentice:
            return None
        if programme_months is None:
            return self.apprentice[-1].comporto_days
        held = [
            a.comporto_days
            for a in self.apprentice
            if programme_months > a.programme_months_over
        ]
        return held[-1] if held else None
