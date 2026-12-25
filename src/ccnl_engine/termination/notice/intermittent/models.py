"""The notice a CCNL gives an intermittent worker it dismisses."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["IntermittentNotice"]


class IntermittentNotice(BaseModel):
    """The notice of a dismissed intermittent worker, on the hours he worked.

    FISM, Allegato 4 (15 September 2017) art. 13: "qualora il lavoratore venga
    licenziato per giustificato motivo soggettivo o oggettivo, ha diritto ad un
    periodo di preavviso retribuito di durata pari al 10% della prestazione
    lavorativa effettuata nell'ultimo anno solare".

    Attributes:
        role: Role code (``Employment.roles``) of the intermittent worker.
        worked_share: Share of the hours of the last year that is the notice.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    role: str = Field(min_length=1)
    worked_share: Decimal = Field(gt=Decimal(0), le=Decimal(1))
    provenance: RuleProvenance
