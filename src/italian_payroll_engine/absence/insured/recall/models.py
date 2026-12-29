"""The indemnity of a worker recalled to arms, and who pays it.

L. 653/1940 art. 1, which C. Cost. 136/1984 extends to the operai: "per i
primi due mesi una indennità mensile pari alla retribuzione", at most two
monthly pays in a year, then "una indennità mensile pari alla differenza"
between the pay and the military treatment.  The Cassa INPS of art. 3 bears
it: INPS pays some categories directly and the employer advances it to the
others, offsetting it against the contributions (INPS service page on the
indemnity, updated 31 January 2025).

A CCNL says what the recall does to the employment: Commercio art. 182 keeps
the post, counts the period for the seniority steps and the notice only, and
puts "l'equivalente della normale retribuzione" in the TFR base.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["MilitaryRecallRates", "MilitaryRecallRules"]


class MilitaryRecallRates(BaseModel):
    """The statutory indemnity of the recall (L. 653/1940 art. 1).

    Attributes:
        full_pay_months: Months of the recall paid at the whole pay, at most
            that many in a year, 2.
        provenance: Source of the measure.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    full_pay_months: int = Field(ge=1)
    provenance: RuleProvenance


class MilitaryRecallRules(BaseModel):
    """The treatment of the recall a CCNL sets, and who pays the indemnity.

    The recall days stop the accrual of the ferie and the extra months and
    keep the TFR base, the period counting for the seniority steps and the
    notice alone.

    Attributes:
        inps_pays_directly: Categories INPS pays the indemnity to directly:
            the payslip carries none.  The employer advances it to the
            other categories.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    inps_pays_directly: tuple[WorkerCategory, ...] = ()
    provenance: RuleProvenance
