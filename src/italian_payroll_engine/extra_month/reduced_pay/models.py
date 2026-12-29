"""Opt-in thirteenth reduction during periods of reduced pay."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class ReducedPayRule(BaseModel):
    """Whether a signed clause scales ratei with reduced pay and its source."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    enabled: bool
    provenance: RuleProvenance
