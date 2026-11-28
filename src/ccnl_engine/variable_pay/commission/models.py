"""The levels a CCNL pays partly by sales commission."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["CommissionGuarantee", "CommissionLevels"]


class CommissionLevels(BaseModel):
    """Levels whose extra months hold the average of the commissions.

    Commercio, protocollo operatori di vendita art. 15: "Per l'Operatore di
    Vendita retribuito anche con provvigione [...] per retribuzione si
    intende la media mensile dei guadagni globali percepiti nei dodici mesi
    precedenti"; art. 220 c. 3: the tredicesima of the commission-paid
    staff "sulla base della media delle provvigioni".

    Attributes:
        levels: The level codes.
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...] = Field(min_length=1)
    provenance: RuleProvenance


class CommissionGuarantee(BaseModel):
    """The monthly minimum of the staff paid by commission.

    Commercio art. 217: the fixed part and the commissions must give "una
    media mensile [...] superiore almeno del 5% [...] alla paga base
    nazionale conglobata"; the minimum is paid "mensilmente [...] tutte le
    volte che tale minimo, tra stipendio e provvigione, non sia raggiunto".

    Attributes:
        share: The minimum as a share of the level's paga base (1.05).
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    share: Decimal = Field(gt=Decimal(1), le=Decimal(2))
    provenance: RuleProvenance
