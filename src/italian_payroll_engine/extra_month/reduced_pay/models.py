"""Opt-in thirteenth reduction during periods of reduced pay."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class ReducedPayRule(BaseModel):
    """Whether a signed clause scales ratei with reduced pay and its source.

    ``preserve_parental`` leaves parental ratei whole where the reduction
    clause does not override D.Lgs. 151/2001 art. 34(5).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    enabled: bool
    preserve_parental: bool = False
    provenance: RuleProvenance
