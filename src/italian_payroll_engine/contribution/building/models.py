"""The yearly cut of the employer contributions of the building firms.

D.L. 244/1995 art. 29 c. 2 (L. 341/1995): each year a decree sets the cut
of the INPS contributions "diverse da quelle di pertinenza del Fondo
pensioni lavoratori dipendenti" of the operai on 40 weekly hours.  Whether
the INPS admitted the firm (form Rid-Edil, code 7N) is known to the employer
only: :attr:`~italian_payroll_engine.employer.inputs.EmployerProfile.building_reduction`
states it.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.types import NonNegativeRate, PercentageRate

__all__ = ["BuildingReduction"]


class BuildingReduction(BaseModel):
    """The cut of the year, read from its decree.

    Attributes:
        share: Share of the contributions other than the pension ones cut.
        excluded_rate: Part of the employer rate the cut does not touch
            (the 0.30% of art. 25 c. 4 L. 845/1978).
        provenance: The decree and the INPS circular of the year.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    share: PercentageRate
    excluded_rate: NonNegativeRate
    provenance: RuleProvenance
