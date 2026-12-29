"""The diaria fissa agreed with a worker and what the CCNL says of it."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["AgreedDiaria"]


class AgreedDiaria(BaseModel):
    """The levels whose diaria is the individual agreement's, not the CCNL's.

    Commercio art. 183 pays its diaria "fatta eccezione per gli operatori di
    vendita", whose diaria fissa is agreed (protocollo operatori di vendita
    art. 11): "La diaria fissa costituirà ad ogni effetto per il 50% parte
    integrante della retribuzione", and for the days not travelled of the
    period agreed "una indennità nella misura di 2/5 della diaria".  An event
    of these levels without ``daily_amount`` is paid none, with a notice.

    Attributes:
        levels: Level codes the clause applies to.
        role: Role (``Employment.roles``) of the workers of those levels it is
            for (Chimica art. 19 point 2, the operatori di vendita); ``None``
            for every one.
        not_travelled_share: Share of the diaria paid for a day the worker
            was not sent travelling (``TravelAllowanceEvent.not_travelled``).
        pay_share: Share of the diaria that is pay for the istituti
            riflessi: the TFR base, the extra months, the ferie and the paid
            permits, the sickness, injury, maternity and gender-violence
            leave, the residual leave and the notice.
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...] = Field(min_length=1)
    role: str | None = None
    not_travelled_share: Decimal = Field(gt=Decimal(0), le=Decimal(1))
    pay_share: Decimal = Field(gt=Decimal(0), le=Decimal(1))
    provenance: RuleProvenance
