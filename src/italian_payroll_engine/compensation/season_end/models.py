"""A bonus by month of a seasonal contract, paid when it ends."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["SeasonEndBonus", "SeasonEndRate"]


class SeasonEndRate(BaseModel):
    """The amount of a month of the contract for some levels.

    Attributes:
        levels: Codes of the levels.
        monthly: Amount of each month, a series by date.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...] = Field(min_length=1)
    monthly: TimeSeries


class SeasonEndBonus(BaseModel):
    """A bonus paid at the end of a seasonal fixed-term contract.

    Terme Federterme art. 38: "Alle lavoratrici ed ai lavoratori assunti a
    tempo determinato in relazione alla stagione termale viene corrisposto,
    contestualmente al trattamento di fine rapporto, un importo [...] per
    ogni mese di durata del rapporto di lavoro"; "in frazione di mese, si
    procede alla corresponsione delle quote giornaliere (26 esimi) rapportate
    alla presenza effettiva"; it counts neither for "i vari istituti, legali
    e contrattuali" nor for the TFR.

    Attributes:
        rates: Amounts by level; a level in none of them is paid nothing.
        day_divisor: Daily quotas of a month.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rates: tuple[SeasonEndRate, ...] = Field(min_length=1)
    day_divisor: Decimal = Field(gt=0)
    provenance: RuleProvenance

    def rate_of(self, level: str) -> TimeSeries | None:
        """Return the monthly amount of ``level``.

        Returns:
            The series, ``None`` for a level the clause does not name.
        """
        return next((r.monthly for r in self.rates if level in r.levels), None)
