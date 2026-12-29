"""The levels a CCNL pays partly by sales commission."""

from __future__ import annotations

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["CommissionGuarantee", "CommissionLevels", "CommissionPay"]


class CommissionLevels(BaseModel):
    """Levels whose extra months or ferie hold the average of the commissions.

    Alimentaristi cooperative, protocollo V.P. art. 2: "la determinazione del
    trattamento retributivo per ferie e 13^ terrà conto della media mensile di
    tali elementi percepiti nei 12 mesi precedenti".

    Attributes:
        levels: The level codes.
        role: The role code (``Employment.roles``) of the workers paid by
            commission, when the levels hold others too (Alimentaristi
            cooperative, protocollo V.P. art. 2: the viaggiatori o piazzisti
            of levels 2 and 3); ``None`` for every worker of the levels.
        runs: The extra months that hold the average (the V.P.: the
            tredicesima only, art. 5 giving the 14th its own base), and
            ``leave`` for the ferie taken or left at the end (Chimica, Appendix
            3, art. 31: "per ferie e 13a mensilità").
        flat_mission_share: Portion of the caller-stated monthly flat mission
            allowance entering the thirteenth (ABI ACRI legacy, art. 51 c. 4).
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...] = Field(min_length=1)
    role: str | None = None
    runs: tuple[Literal["thirteenth", "fourteenth", "leave"], ...] = (
        "thirteenth",
        "fourteenth",
    )
    flat_mission_share: Decimal | None = Field(
        default=None, ge=Decimal(0), le=Decimal(1)
    )
    provenance: RuleProvenance


class CommissionGuarantee(BaseModel):
    """The monthly minimum of the staff paid by commission.

    Commercio art. 221: the fixed part and the commissions must give "una
    media mensile [...] superiore almeno del 5% [...] alla paga base
    nazionale conglobata"; the minimum is paid "mensilmente [...] tutte le
    volte che tale minimo, tra stipendio e provvigione, non sia raggiunto".

    Attributes:
        share: The minimum as a share of the level's paga base (1.05).
        annual_floor_role: Role whose extra months and ferie pay the greater of
            annual average commissions and the level minimum, instead of the
            fixed part plus average. None leaves the ordinary rules unchanged.
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    share: Decimal = Field(ge=Decimal(1), le=Decimal(2))
    annual_floor_role: str | None = None
    annual_floor_minimum: Decimal | None = None
    provenance: RuleProvenance


class CommissionPay(BaseModel):
    """The institutes that hold the average commissions of the worker.

    Commercio pays them "la retribuzione di fatto" (art. 212), commissions
    included, each on the average of its own window: the current year for the
    tredicesima (art. 224), twelve months for the quattordicesima (art. 225),
    the colleagues' for the ferie (art. 164), the last calendar half-year for
    the overtime premium (art. 152), three years for the notice (art. 2121
    c.c.).  Twelve months also serve the institutes whose clause gives none.

    Attributes:
        average_levels: Levels whose every institute reads the average of the
            twelve months before (operatori di vendita, protocol art. 15: "per
            retribuzione si intende la media mensile dei guadagni globali
            percepiti nei dodici mesi precedenti"); a worker of the other
            levels is paid by commission when the run says so.
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    average_levels: tuple[str, ...] = ()
    provenance: RuleProvenance
