"""The clause that counts a parental leave for some extra months only from a day."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["ParentalLeaveAccrual"]


class ParentalLeaveAccrual(BaseModel):
    """Extra months whose ratei a parental leave accrues only from a day.

    Before ``accrues_from`` a day of parental leave is an unpaid absence for
    the extra months of ``kinds`` and takes its share off their rateo, as
    Turismo art. 161 c. 5-6 does for the quattordicesima: "A decorrere dal
    1° dicembre 2027, i periodi di congedo parentale saranno computati ai
    fini dell'integrale maturazione e corresponsione della quattordicesima
    mensilità".  The other extra months keep the leave (the 13th by art. 34
    c. 5 D.Lgs. 151/2001).

    Attributes:
        kinds: The extra months the leave days before ``accrues_from`` do
            not accrue.
        accrues_from: First day of parental leave that accrues them.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    kinds: tuple[ExtraMonthKind, ...] = Field(min_length=1)
    accrues_from: date
    provenance: RuleProvenance
