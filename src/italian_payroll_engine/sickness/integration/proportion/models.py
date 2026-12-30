"""The sickness of a short fixed-term contract, in proportion to its length."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.comporto.prolonged.models import (
        ProlongedComporto,
    )
    from italian_payroll_engine.sickness.integration.band.models import (
        SicknessSeniorityBand,
    )

__all__ = ["ContractProportion"]


class ContractProportion(BaseModel):
    """Full pay and comporto of a contract as a share of the first band.

    Federmeccanica Sez. Quarta Titolo I art. 4: "Per i contratti con durata
    fino a 24 mesi [...] i periodi di conservazione del posto e di
    trattamento economico previsti [...] per i lavoratori con anzianità di
    servizio fino a 3 anni compiuti si applicano secondo il principio di
    proporzionalità diretta".

    Attributes:
        months_until: Longest planned contract in proportion, in months.
        whole_months: Months the days of the first band are whole at.  The
            clause does not say it: 24, the longest contract in proportion,
            and not the 36 of the seniority, which pay fewer days.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    months_until: int = Field(ge=1)
    whole_months: int = Field(ge=1)
    provenance: RuleProvenance

    def days(self, days: int, months: int) -> int:
        """Return ``days`` in proportion to a contract of ``months``.

        Returns:
            The share of the days, a fraction as a whole day.
        """
        return math.ceil(days * months / self.whole_months)

    def band(self, band: SicknessSeniorityBand, months: int) -> SicknessSeniorityBand:
        """Return ``band`` for a contract of ``months``.

        Returns:
            The band with its full pay and its comporto in proportion.
        """
        return band.model_copy(
            update={
                "full_pay_days": self.days(band.full_pay_days, months),
                "comporto_days": self.days(band.comporto_days, months),
            }
        )

    def prolonged(
        self, prolonged: ProlongedComporto | None, months: int
    ) -> ProlongedComporto | None:
        """Return the comporto prolungato for a contract of ``months``.

        Returns:
            Its first band in proportion; ``None`` without one.
        """
        if prolonged is None:
            return None
        first = prolonged.bands[0]
        days = self.days(first.comporto_days, months)
        own = first.model_copy(update={"comporto_days": days})
        return prolonged.model_copy(update={"bands": (own,)})
