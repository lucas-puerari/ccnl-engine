"""A change of the cadence of the seniority increments on a date."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["CadenceChange"]


class CadenceChange(BaseModel):
    """The cadence the increments followed before a renewal changed it.

    Turismo Confesercenti, renewal of 18 July 2018: "Dal 1° gennaio 2018,
    gli scatti di anzianità vengono riconosciuti con cadenza quadriennale"
    and, "con riferimento al solo scatto di anzianità in corso di
    maturazione alla data del 31 dicembre 2017", the triennial cadence of
    the CCNL of 2010 still holds.  The increments matured before
    ``changed_on`` and the one in progress on the day before it follow
    ``previous_cadence_months``; every later one follows the
    ``cadence_months`` of the rule.  A service that starts on or after
    ``changed_on`` follows the new cadence throughout.

    Attributes:
        previous_cadence_months: Months between increments before the change.
        changed_on: First day of the new cadence.
        provenance: Source of the transitional clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    previous_cadence_months: int = Field(gt=0)
    changed_on: date
    provenance: RuleProvenance
