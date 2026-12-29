"""What a change of owner of the firm does to the notice."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import DismissalGround
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["OwnershipChange", "OwnershipDoubling"]


class OwnershipChange(BaseModel):
    """What a CCNL owes a worker who resigns after a change of ownership.

    Chimica affini PMI art. 49 (CCNL 17 December 2009, PDF p. 246): the
    quadri have "in caso di trasferimento di proprietà dell'azienda, un
    trattamento - aggiuntivo al T.F.R. - pari ad un terzo dell'indennità
    sostitutiva del preavviso spettante in caso di licenziamento, sempre che,
    entro 90 giorni dalla data legale dell'avvenuto cambiamento, procedano alla
    risoluzione del rapporto di lavoro senza effettuazione del preavviso".

    Attributes:
        category: Category of the workers the clause is for.
        within_days: Days from the change the resignation must fall in.
        divisor: What the indemnity of a dismissal is divided by.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    category: WorkerCategory
    within_days: int = Field(ge=1)
    divisor: Decimal = Field(gt=0)
    provenance: RuleProvenance


class OwnershipDoubling(BaseModel):
    """The notice of the employer soon after the property changed hands.

    Portieri art. 143 c. 4: "In caso di risoluzione del rapporto di lavoro che
    intervenga entro un anno dal trasferimento di proprietà o dalla formazione
    del condominio [...] i termini di preavviso [...] sono raddoppiati. Resta
    fermo il maggior preavviso per la specifica ipotesi di cui all'art. 133".

    Attributes:
        levels: The levels whose notice is doubled.
        within_months: Months from the change the act must fall in.
        except_grounds: Grounds of dismissal whose own notice stands.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...] = Field(min_length=1)
    within_months: int = Field(ge=1)
    except_grounds: tuple[DismissalGround, ...] = ()
    provenance: RuleProvenance
