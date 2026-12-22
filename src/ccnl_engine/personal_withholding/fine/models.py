"""The caps a CCNL sets on a disciplinary fine below the legal one."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["FineCap"]


class FineCap(BaseModel):
    """A cap on the fines of some levels, as a share of one day of pay.

    Commercio, protocollo operatori di vendita art. 22 point 3: "multa in
    misura non eccedente l'importo di mezza giornata di retribuzione"; art. 7
    a), for an unjustified absence of up to three days: "multa non eccedente
    un importo pari al 10% (dieci per cento) della retribuzione stessa", the
    "retribuzione giornaliera di fatto" of the same sentence.

    Attributes:
        levels: Level codes the clause applies to.
        daily_share: Share of one day of pay the fine may reach, the monthly
            pay over the days of the CCNL absence rule.
        unjustified_absence: Whether the cap is that of the fine for an
            unjustified absence; ``False`` for the other fines.
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...] = Field(min_length=1)
    daily_share: Decimal = Field(gt=Decimal(0), le=Decimal(1))
    unjustified_absence: bool = False
    provenance: RuleProvenance
