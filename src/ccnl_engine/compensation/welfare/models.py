"""The clause of a yearly welfare credit."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.agreement.validity.rules import TimeSeries
from ccnl_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["WelfareCredit"]


class WelfareCredit(BaseModel):
    """Welfare the employer makes available each year, no sum of the payslip.

    Autoscuole art. 51: "strumenti di welfare per un valore di 200,00 euro",
    owed to the workers "superato il periodo di prova, in forza alla data del
    1° gennaio di ogni anno", those on a fixed term "purché abbiano maturato
    almeno tre mesi di anzianità di servizio nel corso di ciascun anno".

    Attributes:
        yearly: Value of the year, by date.
        fixed_term_months: Months of service in the year a fixed-term worker
            needs.
        year_end: Whether it is of whoever is in service at the end of the
            year, or leaves in its last four months (FISM art. 45: "in forza al
            1° settembre di ciascun anno o successivamente assunti entro il 31
            dicembre", by 24 December), in place of who is on 1 January.
        part_time_proportional: Whether a part-time worker has it in proportion.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    yearly: TimeSeries
    fixed_term_months: int = Field(ge=1)
    year_end: bool = False
    part_time_proportional: bool = False
    service_months_proportional: bool = False
    fixed_term_contract_duration: bool = False
    provenance: RuleProvenance
