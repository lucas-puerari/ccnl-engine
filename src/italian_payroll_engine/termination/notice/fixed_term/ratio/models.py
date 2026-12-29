"""Notice expressed as days per contracted days of a fixed term."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class ContractNoticeRatio(BaseModel):
    """One day per ``contract_days`` with a ceiling and resignation divisor."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    contract_days: int = Field(ge=1)
    maximum_days: int = Field(ge=1)
    resignation_divisor: int = Field(default=1, ge=1)
    provenance: RuleProvenance
