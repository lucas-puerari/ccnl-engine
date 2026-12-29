"""The clause that leaves the salario contrattuale to the provincial contracts."""

from __future__ import annotations

from datetime import date
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["ProvincialPay"]


class ProvincialPay(BaseModel):
    """A salario contrattuale of the provincial contracts, over the national floor.

    Operai agricoli art. 50: the "salario contrattuale" is "definito dai
    contratti provinciali", which "non possono definire [...] salari
    contrattuali inferiori ai minimi di area".  The tables of the CCNL are the
    floor, not the pay of the worker.

    Attributes:
        restated_from: The days a provincial wage or the floor under it moved,
            in order: an excess over the minimo in force from an earlier day
            is no longer the excess.
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    restated_from: tuple[date, ...] = Field(default=())
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _in_order(self) -> Self:
        if list(self.restated_from) != sorted(set(self.restated_from)):
            msg = "restated_from are distinct days in order"
            raise ValueError(msg)
        return self

    def restated_on(self, day: date) -> date:
        """Return the last day a wage moved, on ``day`` or before.

        Returns:
            The last of ``restated_from`` up to ``day``, the first day of the
            calendar without one.
        """
        return max((d for d in self.restated_from if d <= day), default=date.min)
