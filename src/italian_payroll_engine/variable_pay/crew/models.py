"""The pay of an absent member of a crew, shared by those who did the work."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["CrewCover"]


class CrewCover(BaseModel):
    """The clause that shares the pay of an absent member among the crew.

    Federmeccanica, Section four, Title II art. 9 (p. 77), steel plants: "la
    retribuzione globale di fatto che sarebbe spettata allo stesso verrà
    ripartita tra i lavoratori della squadra che hanno partecipato al lavoro".

    Attributes:
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    provenance: RuleProvenance
