"""The levels a CCNL places a fixed term of reinsertion at."""

from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["FixedTermEntryPay", "TermComporto"]


class TermComporto(BaseModel):
    """The sick days a fixed term of reinsertion keeps the job for.

    Attributes:
        months_until: Longest agreed length, in months, of the terms it holds
            for.
        days: Sick days of the whole contract, summed over its episodes.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    months_until: int = Field(ge=1)
    days: int = Field(ge=1)


class FixedTermEntryPay(BaseModel):
    """A fixed term placed below its level, by equal parts of its length.

    Comunicazione artigianato art. 38 bis, for the hires over 29 and for who
    has lost a job: "durante il rapporto di lavoro la categoria di
    inquadramento sarà così determinata: prima metà del periodo: inferiore di
    due livelli rispetto a quello spettante per le mansioni [...]; seconda
    metà del periodo: inferiore di un livello".

    Attributes:
        levels_below: Levels below the one of the duties in each equal part
            of the agreed term, in order; the lowest level of the CCNL is the
            floor.
        max_months: Longest term the clause allows, extensions and renewals
            included.
        comporto: Sick days the job is kept for, by the length of the term, in
            place of those of the CCNL; empty when the clause sets none.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels_below: tuple[int, ...] = Field(min_length=2)
    max_months: int = Field(ge=2)
    comporto: tuple[TermComporto, ...] = ()
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _in_order(self) -> Self:
        """Keep the parts rising to the level, and the comporto to the term.

        Returns:
            The clause.

        Raises:
            ValueError: When a part is no higher than the one before it, or
                the comporto does not rise to ``max_months``.
        """
        parts = list(self.levels_below)
        if parts[-1] < 1 or parts != sorted(set(parts), reverse=True):
            msg = "levels_below must fall from part to part and stay above zero"
            raise ValueError(msg)
        ends = [band.months_until for band in self.comporto]
        if ends and (ends != sorted(set(ends)) or ends[-1] != self.max_months):
            msg = "comporto must rise in months_until up to max_months"
            raise ValueError(msg)
        return self
