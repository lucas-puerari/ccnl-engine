"""What a transfer is paid: days of diaria, a share or months of pay, an amount."""

from __future__ import annotations

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = [
    "RelocationDays",
    "RelocationMonths",
    "RelocationScope",
    "RelocationSettlement",
    "RelocationShare",
]

#: How far a transfer goes, from the same province to beyond the next region.
RelocationScope = Literal["province", "region", "next_region", "further"]


class RelocationShare(BaseModel):
    """A transfer paid a share of the monthly pay of its first days.

    Lavoro domestico art. 32 c. 2: "per i primi 15 giorni di assegnazione
    alla nuova sede di lavoro, una diaria pari al 20% della retribuzione
    globale di fatto afferente tale periodo".  Logistica art. 33 c. 4: "una
    tantum, nella misura di una intera retribuzione globale mensile, e, per i
    lavoratori con famiglia, un quarto della retribuzione mensile per ogni
    familiare a carico", which is one day at the whole month.

    Attributes:
        rate: Share of the pay of each day.
        divisor: Days of a month of pay.
        max_days: First days of the transfer paid; state it in one event.
        family_share: Part of the worker's diaria added for each dependant
            or child moving along; ``None`` when the CCNL pays none.
        excluded: Codes of the allowances the monthly pay leaves out.
        tfr_base: What of the diaria enters the TFR base, when not the rule
            of the trasferta; an event that states its own wins.
        provenance: Source of the clause, when not the one of the trasferta.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: Decimal = Field(gt=0, le=1)
    divisor: Decimal = Field(gt=0)
    max_days: int = Field(ge=1)
    family_share: Decimal | None = Field(default=None, gt=0, le=1)
    excluded: tuple[str, ...] = ()
    tfr_base: Literal["none", "whole"] | None = None
    provenance: RuleProvenance | None = None


class RelocationDays(BaseModel):
    """Days of diaria a transfer pays to the workers of some levels.

    Commercio, Protocollo operatori di vendita art. 10: "È dovuta inoltre la
    diaria per giorni 10 all'Operatore di Vendita celibe o senza congiunti
    conviventi a carico e per giorni 20 oltre un giorno per ogni figlio a
    carico all'Operatore di Vendita con famiglia".  The worker's own diaria
    is paid for these days, none for each member of the family.  The days
    are the whole of the transfer: state it in one event, since each event
    of a transfer is paid them.

    Attributes:
        levels: Level codes the clause applies to.
        alone: Days of a worker without dependants living with them.
        family: Days of a worker with a family.
        per_child: Days added for each dependent child.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...] = Field(min_length=1)
    alone: int = Field(ge=1)
    family: int = Field(ge=1)
    per_child: int = Field(default=0, ge=0)


class RelocationMonths(BaseModel):
    """Months of pay a transfer pays, by the family and the lodging.

    Terme Federterme art. 41 III: "una indennità pari ad una mensilità di
    retribuzione se avente familiari a carico e mezza mensilità se non avente
    carichi di famiglia"; IV: "Nel caso che l'Azienda metta a disposizione del
    lavoratore un alloggio nella nuova sede di lavoro tali indennità sono
    ridotte alla metà".  Edilizia ANCE art. 57: half a month or a month of
    the elements 1 to 5 of art. 44 and "cinque giornate degli elementi di cui
    sopra per ogni componente il nucleo familiare che con lui si trasferisce".

    Attributes:
        alone: Months of a worker without dependants.
        family: Months of a worker with dependants.
        lodged_share: Share paid when the employer gives a lodging at the new
            place (``TravelAllowanceEvent.meals_lodging`` other than
            ``"none"``).
        excluded: Codes of the elements the month of pay leaves out.
        superminimi: Whether the individual elements paid in the extra months
            are in the month of pay.
        member_hours: Hours of pay added for each dependant or child moving
            along; ``None`` when the CCNL pays none.
        divisor: Hours of a month of pay, with ``member_hours``; Multiservizi
            art. 29 states the part of the month itself, "1/15 della stessa
            per ogni familiare a carico": one over 15.
        diaria: Amount of a day of diaria added to the months (Mobilità Area AF
            art. 78.1 b: "un compenso pari all'indennità di trasferta [...]
            pari a 15 giorni"); ``None`` for none.
        days_alone: Days of that diaria of a worker without dependants.
        days_family: Days of that diaria of a worker with dependants.
        by_scope: The clause of each distance of the transfer
            (``TravelAllowanceEvent.relocation_scope``), in place of this one;
            empty for one clause at any distance.
        tfr_base: What of it enters the TFR base, when not the rule of the
            trasferta; an event that states its own wins.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    alone: Decimal = Field(gt=0)
    family: Decimal = Field(gt=0)
    lodged_share: Decimal = Field(default=Decimal(1), gt=0, le=1)
    excluded: tuple[str, ...] = ()
    superminimi: bool = False
    member_hours: Decimal | None = Field(default=None, gt=0)
    divisor: Decimal = Field(default=Decimal(173), gt=0)
    diaria: TimeSeries | None = None
    days_alone: int = Field(default=0, ge=0)
    days_family: int = Field(default=0, ge=0)
    by_scope: dict[RelocationScope, RelocationMonths] = Field(default_factory=dict)
    tfr_base: Literal["none", "whole"] | None = None


class RelocationSettlement(BaseModel):
    """A fixed amount paid once for a transfer, by the family.

    Forze di polizia, D.P.R. 51/2009 art. 14 c. 5: "all'atto del trasferimento
    del nucleo familiare nella nuova sede di servizio, [...] un'indennità di
    euro 1.500,00. Tale indennità è corrisposta nella misura di euro 775,00 al
    personale senza famiglia a carico o al seguito".

    Attributes:
        alone: Amount of a worker no dependant or child moves with.
        family: Amount of a worker at least one of them moves with.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    alone: TimeSeries
    family: TimeSeries
    provenance: RuleProvenance
