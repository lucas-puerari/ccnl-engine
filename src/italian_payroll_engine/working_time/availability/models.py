"""The CCNL rule of the availability allowance of intermittent work."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["IntermittentAvailability"]


class IntermittentAvailability(BaseModel):
    """The indennità di disponibilità of a lavoro intermittente.

    D.Lgs. 81/2015 art. 16: a monthly allowance the CCNL sets, for the
    worker who binds to answer a call, outside every institute of law or
    contract.  Studi art. 58: "nella misura del 30% della retribuzione. La
    base di calcolo è costituita dalla normale retribuzione di cui all'art.
    135 del presente CCNL e dai ratei di mensilità aggiuntive".

    Attributes:
        rate: Share of the monthly normale retribuzione.
        with_extra_months: Whether the base holds the ratei of the extra
            months: the monthly pay times the months of the year over 12.
        monthly_payments: The monthly payments a year of the CCNL, set by the
            engine for a worker paid by the hour, whose own payments are
            twelve; ``None`` reads those of the run.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: Decimal = Field(gt=Decimal(0), le=Decimal(1))
    with_extra_months: bool
    monthly_payments: TimeSeries | None = None
    provenance: RuleProvenance
