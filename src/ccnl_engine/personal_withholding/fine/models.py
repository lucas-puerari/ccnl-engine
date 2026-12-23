"""The caps a CCNL sets on a disciplinary fine below the legal one."""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["FineCap"]


class FineCap(BaseModel):
    """A cap on the fines of some levels, a share of a day or hours of pay.

    Commercio, protocollo operatori di vendita art. 22 point 3: "multa in
    misura non eccedente l'importo di mezza giornata di retribuzione"; art. 7
    a), for an unjustified absence of up to three days: "multa non eccedente
    un importo pari al 10% (dieci per cento) della retribuzione stessa", the
    "retribuzione giornaliera di fatto" of the same sentence.  Terme art. 62
    II b): "multa fino a tre ore di normale retribuzione".

    Attributes:
        levels: Level codes the clause applies to.
        daily_share: Share of one day of pay the fine may reach, the monthly
            pay over the days of the CCNL absence rule; ``None`` with
            :attr:`hours`.
        hours: Hours of the CCNL hourly base the fine may reach, instead.
        unjustified_absence: Whether the cap is that of the fine for an
            unjustified absence; ``False`` for the other fines, that one
            included without a cap of its own.
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...] = Field(min_length=1)
    daily_share: Decimal | None = Field(default=None, gt=Decimal(0), le=Decimal(1))
    hours: Decimal | None = Field(default=None, gt=Decimal(0))
    unjustified_absence: bool = False
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _one_measure(self) -> Self:
        """Require a share of a day or a number of hours.

        Returns:
            The cap.

        Raises:
            ValueError: With both or neither.
        """
        if (self.daily_share is None) is (self.hours is None):
            msg = "a fine cap is a daily_share or hours"
            raise ValueError(msg)
        return self
