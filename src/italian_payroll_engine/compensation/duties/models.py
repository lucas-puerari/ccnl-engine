"""What a CCNL pays for the duties of a higher level done for a time."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["HigherDutiesPay", "ReplacementRetention", "SplitPassage"]


class ReplacementRetention(BaseModel):
    """Share of the level difference kept after replacing an absent worker."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    after_months: int = Field(ge=1)
    fraction: Decimal = Field(gt=0, le=1)
    provenance: RuleProvenance


class SplitPassage(BaseModel):
    """The time on higher duties that gives the level, in periods added up.

    Attributes:
        above_months: Months the periods must exceed together.
        within_months: Months they are added up in.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    above_months: int = Field(ge=1)
    within_months: int = Field(ge=2)


class HigherDutiesPay(BaseModel):
    """The difference between the pay of the worker and the higher minimum.

    Unimatica art. 37: "un compenso di importo pari alla differenza fra la
    retribuzione di fatto percepita e quella minima del predetto livello
    superiore".  The increments of seniority and the individual elements are
    pay the worker already has, so they lower the difference unless the
    clause expressly adds the gap between the two minimums to the whole
    worker's own pay.

    Attributes:
        left_out: Codes of the allowances that are no part of the pay
            compared, as they are owed at either level.
        difference_between_minimums: Add the difference of national minima
            to the worker's entire own pay, without subtracting seniority.
        passage_months: Months in a row after which the worker acquires the
            level.
        split_passage: The same for periods added up.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    left_out: tuple[str, ...] = ()
    difference_between_minimums: bool = False
    passage_months: int = Field(ge=1)
    split_passage: SplitPassage
    provenance: RuleProvenance
