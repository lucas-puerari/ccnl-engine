"""Destinations of an apprenticeship the CCNL admits but does not price.

A CCNL may admit an apprenticeship towards a level (Assofarm art. 7 c. 4:
"Primo livello farmacista collaboratore, Secondo, Terzo e Quarto livello")
while the annex that sets its pay names only some of them.  Such a level is
not out of the contract: the run is refused because the pay schedule is not
sourced, and the refusal names the data to acquire.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["UnsourcedDestination"]


class UnsourcedDestination(BaseModel):
    """Levels the CCNL admits as apprenticeship destinations, unpriced.

    Attributes:
        levels: The destination levels.
        missing: The data to acquire to price them, e.g. the economic
            progression of the annex.
        provenance: The clause that admits the levels.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...] = Field(min_length=1)
    missing: str = Field(min_length=1)
    provenance: RuleProvenance
