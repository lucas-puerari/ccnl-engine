"""The monthly sum of a worker with tuberculosis past the paid days."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["TuberculosisAllowance"]


class TuberculosisAllowance(BaseModel):
    """A sum a month while the job is kept and the treatment is over.

    Distribuzione cooperativa art. 164 c. 6: after the 180 days "avrà diritto
    solo ad una indennità integrativa di euro 15,49 mensili per tutto il periodo
    in cui si mantiene il diritto [...] alla conservazione del posto".

    Attributes:
        monthly: The sum of a whole month; the days of it count by the calendar.
        kept_months: Months the job is kept from the first day of the illness.
        after_discharge_months: Months the job is kept after a hospital stay.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    monthly: Decimal = Field(gt=Decimal(0))
    kept_months: int = Field(ge=1)
    after_discharge_months: int = Field(ge=1)
    provenance: RuleProvenance
