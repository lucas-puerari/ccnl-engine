"""An allowance of the CCNL a province counts in its hourly percentages."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["CountedAllowance"]


class CountedAllowance(BaseModel):
    """A fixed allowance of the CCNL the local practice adds to a percentage.

    Edilizia ANCE, art. 24: the EDR is not among the elements of point 3, and
    the note to the article leaves in force "eventuali specifiche discipline in
    atto a livello locale".  The table of Vicenza prints the 4.95% and the
    18.5% on the pay with the EDR in it, the one of Napoli without it.

    Attributes:
        code: Code of the allowance of the levels of the CCNL.
        percentages: Codes of the hourly percentages
            (``parameters.hourly_pay.percentages``) that count it.
        provenance: Source of the practice.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str = Field(min_length=1)
    percentages: frozenset[str] = Field(min_length=1)
    provenance: RuleProvenance
