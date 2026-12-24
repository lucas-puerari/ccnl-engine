"""The workers a CCNL pays a raise of the minimo in place of the trasferta."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["TravelReplacement"]


class TravelReplacement(BaseModel):
    """Workers outside the trasferta, paid an amount the data cannot price.

    Confapi art. 7 XI a): the trasferta "non si applica" to those hired only
    for a lot of power, telephone or cable lines; "i minimi di paga base
    contrattuale, al netto dell'ex indennità di contingenza, saranno
    maggiorati del 30 per cento", and the text does not print that indennità.

    Attributes:
        role: Role (``Employment.roles``) of those workers.
        work: Their work, for the message.
        pay: What the CCNL pays them instead, for the message.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    role: str = Field(min_length=1)
    work: str = Field(min_length=1)
    pay: str = Field(min_length=1)
    provenance: RuleProvenance
