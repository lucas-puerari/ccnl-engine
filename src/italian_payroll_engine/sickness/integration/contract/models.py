"""The comporto a CCNL measures on the length of a fixed-term contract."""

from __future__ import annotations

import math

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["ContractShareComporto"]

#: Days of a contractual month, as in the bands of the CCNL that use it.
_MONTH = 30


class ContractShareComporto(BaseModel):
    """Comporto of a fixed-term contract as a part of its planned length.

    Autoscuole art. 41 c. 14: "complessivamente pari ad un terzo della durata
    del contratto a termine con un minimo di 60 giorni"; the pay of the
    company "cessa alla scadenza del periodo di comporto".  Multiservizi art.
    11: "un periodo massimo pari ad un terzo della durata del contratto
    iniziale", without a minimum.

    Attributes:
        divisor: The part, as the number the length is divided by (3).
        minimum_days: Days of the comporto at least.
        maximum_months: Months of the comporto at most (Unionchimica art. 3:
            "un quarto della durata del contratto, fino a un massimo di 6
            mesi di comporto"); ``None`` without a limit.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    divisor: int = Field(ge=1)
    minimum_days: int = Field(default=1, ge=1)
    maximum_months: int | None = Field(default=None, ge=1)
    provenance: RuleProvenance

    def counted(self, months: int) -> int:
        """Return the months of a contract of ``months`` the part is taken of.

        Returns:
            At most those that give ``maximum_months`` of comporto.
        """
        if self.maximum_months is None:
            return months
        return min(months, self.maximum_months * self.divisor)

    def part(self, days: int) -> int:
        """Return the comporto of a contract of ``days``.

        Returns:
            The part, a fraction as a whole day, at least the minimum.
        """
        return max(self.minimum_days, math.ceil(days / self.divisor))

    def days(self, months: int) -> int:
        """Return the comporto of a contract of ``months``.

        Returns:
            :meth:`part` of its months of 30 days.
        """
        return self.part(self.counted(months) * _MONTH)
