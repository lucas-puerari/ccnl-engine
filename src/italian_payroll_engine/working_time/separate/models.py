"""The CCNL rates of the work done apart from the normal hours."""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.working_time.separate.inputs import (
    SeparateWorkKind,
    SeparateWorkTime,
)

__all__ = ["SeparateWork", "SeparateWorkRate"]


class SeparateWorkRate(BaseModel):
    """The premium of one kind of separate work at one time.

    Attributes:
        kind: Why the work stands apart.
        time: When it is done.
        rate: Premium on the normal hour, or an inclusive EUR hourly rate.
        fixed_per_hour: Whether ``rate`` is an inclusive hourly amount.
        minimum_hours: Hours paid at least for one piece of work; ``None``
            when the clause sets no minimum.
        minimum_amount: Minimum cash paid for each intervention, independent
            of the worker's hourly rate.
        levels: Levels entitled to this work's separate payment; ``None``
            means every level.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: SeparateWorkKind
    time: SeparateWorkTime
    rate: TimeSeries
    fixed_per_hour: bool = False
    minimum_hours: Decimal | None = Field(default=None, gt=0)
    minimum_amount: Decimal | None = Field(default=None, gt=0)
    levels: tuple[str, ...] | None = None
    provenance: RuleProvenance


class SeparateWork(BaseModel):
    """The rates of the separate work of a CCNL.

    Attributes:
        rates: At most one rate for a kind and a time.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rates: tuple[SeparateWorkRate, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def _one_rate_each(self) -> Self:
        keys = [(r.kind, r.time) for r in self.rates]
        if len(set(keys)) != len(keys):
            msg = "separate work: one rate for a kind and a time"
            raise ValueError(msg)
        return self

    def rate_of(
        self, kind: SeparateWorkKind, time: SeparateWorkTime
    ) -> SeparateWorkRate | None:
        """Return the rate of a kind of work at a time.

        Returns:
            The rate, ``None`` when the clause has none.
        """
        return next((r for r in self.rates if (r.kind, r.time) == (kind, time)), None)
