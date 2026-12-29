"""A condition of a provincial element the request has no fact for.

A provincial element may be owed only on a condition of the employer the
run does not see: the elemento variabile della retribuzione in full only
when both company indicators of the territorial verification are equal or
positive (Edilizia ANCE Art. 38), the indennità sostitutiva di mensa only
when the employer runs no canteen, the trasporto only without free company
transport.  The CCNL declares the condition
(``parameters.territorial_conditions``); the engine pays the element in
full and, unless the employer states the share of it owed
(``EmployerProfile.territorial_shares``), notices the condition without
blocking the run (maintainer decision of 2026-12-06: an employer option
without a contractual default pays by default, with a notice).
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["TerritorialCondition"]


class TerritorialCondition(BaseModel):
    """The condition a provincial element of the CCNL is owed on.

    Attributes:
        code: Code of the element in the provincial tables of the family.
        condition: What must hold for the element to be owed in full, for
            the notice.
        provenance: Source of the condition.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    condition: str = Field(min_length=1)
    provenance: RuleProvenance
