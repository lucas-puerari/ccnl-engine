"""The least a firm pays to a fund for each worker in a month."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["FundFloor"]


class FundFloor(BaseModel):
    """A least contribution, and the months it is not asked for.

    FNAPE: the A.P.E. contribution is owed on at least 160 hours, a sum in euro
    for each worker, except when the employment begins or ends late or early in
    the month or the absences reach a number of hours (accord of 31 January
    2018, point 4).

    Attributes:
        base: Pay the employer rate is read on for the least sum, which is
            rounded to the euro.
        started_after: Day of the month after which a hire leaves it out.
        ended_before: Day of the month before which a termination does.
        absence_hours: Hours of absence in the month that do.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    base: Decimal = Field(gt=0)
    started_after: int = Field(ge=1, le=31)
    ended_before: int = Field(ge=1, le=31)
    absence_hours: Decimal = Field(gt=0)
    provenance: RuleProvenance
