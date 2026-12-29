"""The CCNL rule that pays the training hours outside the working time."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["PaidTraining"]


class PaidTraining(BaseModel):
    """Training outside the shift the CCNL pays, out of the working time.

    Attributes:
        apprentices_only: Whether only the apprentices' training is paid
            (the clause of an apprenticeship agreement).
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    apprentices_only: bool = True
    provenance: RuleProvenance
