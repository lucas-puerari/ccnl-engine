"""Contractual additional monthly pays on a resignation for just cause."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.termination.notice.rules import add_months


class JustCauseResignation(BaseModel):
    """Extra gross monthly pays and the boundary of the shorter award."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    service_boundary_months: int = Field(gt=0)
    months_through_boundary: int = Field(gt=0)
    months_after_boundary: int = Field(gt=0)
    provenance: RuleProvenance

    def months(self, hired: date, ended: date) -> int:
        """Count four monthly pays through the exact tenth anniversary, six after.

        At EUR 2,742.34 per month these are EUR 10,969.36 and EUR 16,454.04
        in addition to the applicable notice indemnity.

        Returns:
            The number of additional gross monthly pays.
        """
        if ended <= add_months(hired, self.service_boundary_months):
            return self.months_through_boundary
        return self.months_after_boundary
