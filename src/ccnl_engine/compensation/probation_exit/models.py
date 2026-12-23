"""The clause that pays past the last day of an employment ended in probation."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["ProbationExitPay"]


class ProbationExitPay(BaseModel):
    """Pay to the half or to the end of the month of an exit in probation.

    Autoscuole art. 5 c. 5: "la retribuzione fino alla metà o alla fine del
    mese in corso, a seconda che la risoluzione avvenga entro la prima o la
    seconda quindicina del mese stesso", whichever party ends it.

    Attributes:
        longest_months: Months of the longest probation of the CCNL: an exit
            within them, without a stated probation, may owe the pay.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    longest_months: int = Field(ge=1)
    provenance: RuleProvenance
