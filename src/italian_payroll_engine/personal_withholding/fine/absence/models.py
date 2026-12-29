"""Model of the cap of a fine for an unjustified absence, by its days."""

from __future__ import annotations

from decimal import Decimal
from itertools import pairwise
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["AbsenceFineBand", "AbsenceFineCap"]


class AbsenceFineBand(BaseModel):
    """The cap of an absence of up to some days.

    Attributes:
        days_to: Longest absence of the band, in days.
        share: Share of the pay the absence loses the fine may reach.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    days_to: int = Field(ge=1)
    share: Decimal = Field(gt=Decimal(0), le=Decimal(1))


class AbsenceFineCap(BaseModel):
    """The cap of the fine for an unjustified absence, a share of the unpaid pay.

    Turismo art. 139 c. 2: "nel caso di assenza fino a tre giorni, una multa non
    eccedente l'importo del cinque per cento della retribuzione non corrisposta e
    nel caso di assenza fino a cinque giorni una multa non eccedente l'importo
    del dieci per cento".  A longer absence has the cap of every fine alone.

    Attributes:
        bands: The shares by the days of the absence, shortest first.
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    bands: tuple[AbsenceFineBand, ...] = Field(min_length=1)
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _ordered(self) -> Self:
        """Require longer absences in each next band.

        Returns:
            The cap.

        Raises:
            ValueError: When a band does not go past the one before.
        """
        if any(b.days_to <= a.days_to for a, b in pairwise(self.bands)):
            msg = "the bands of absence_fine_cap must go by growing days"
            raise ValueError(msg)
        return self
