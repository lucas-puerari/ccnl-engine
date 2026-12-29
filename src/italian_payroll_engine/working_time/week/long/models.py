"""The maggiorazione of the hours past the CCNL week for some roles."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["LONG_WEEK_RATE", "LongWeekRate"]

#: Code of the allowance that pays a :class:`LongWeekRate`.
LONG_WEEK_RATE = "LONG_WEEK_RATE"


class LongWeekRate(BaseModel):
    """A share of the minimo paid on the hours of a long week past the CCNL's.

    Laterizi art. 68 (CCNL 12 February 2020, PDF p. 71): "Ai lavoratori che
    svolgono mansioni collegate col ciclo produttivo, per le ore prestate
    oltre le 40 e fino alle 50 settimanali, sarà corrisposta, in aggiunta
    alle relative quote orarie di cui sopra, una maggiorazione pari al 5%
    del minimo tabellare e della indennità di contingenza".  The allowance
    :data:`LONG_WEEK_RATE` pays ``rate`` of those elements times the hours
    past the CCNL week over it, to the holders of ``role``; the hourly base
    leaves it out.

    Attributes:
        rate: Share of the minimo and of ``allowances`` (0.05).
        role: Role code of the workers paid it (``ciclo_produttivo``).
        allowances: Codes of the fixed allowances in the base besides the
            minimo (``CONTINGENZA``).
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: Decimal = Field(gt=Decimal(0), le=Decimal(1))
    role: str = Field(min_length=1)
    allowances: tuple[str, ...] = ()
    provenance: RuleProvenance
