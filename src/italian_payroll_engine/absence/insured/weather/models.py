"""The wage guarantee of INPS for a weather stop, and what the CCNL adds."""

from __future__ import annotations

from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.absence.insured.weather.farm.models import FarmGuarantee
from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["WageGuaranteeRates", "WeatherStopRules"]

type _Share = Annotated[Decimal, Field(gt=Decimal(0), le=Decimal(1))]


class WageGuaranteeRates(BaseModel):
    """The ordinary wage guarantee (D.Lgs. 148/2015 art. 3).

    Attributes:
        rate: Share of the pay of the hours not worked, 80% (art. 3 c. 1).
        weather_maximum: The most it pays for a month of weather stops in
            building, gross of ``worker_share``, by year: that of art. 3 cc.
            5-bis and 6, and a fifth more (L. 549/1995 art. 2 c. 17).
        worker_share: Share INPS takes off it, 5.84% (L. 41/1986 art. 26).
        farm: The days the CISOA covers, at the same ``rate`` and ``worker_share``.
        provenance: Source of the measures.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: _Share
    weather_maximum: TimeSeries
    worker_share: _Share
    farm: FarmGuarantee
    provenance: RuleProvenance


class WeatherStopRules(BaseModel):
    """What a building CCNL sets for the hours the weather stops the work.

    Attributes:
        uncounted_hours: Stops of a day up to these hours are not counted: the
            pay does not change (Edilizia ANCE Art. 8: 30 minutes).
        whole_pay_over: Past these hours of stop in the day the employer pays
            the hours on the site up to the whole pay, the first ones included
            (Art. 8: two hours).
        advanced_hours: Hours of integration, asked and not authorised yet,
            the employer advances to a worker (Art. 9: 150), ``None`` for a CCNL
            that sets no limit (Edilizia cooperative Art. 50).
        provenance: The clauses.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    uncounted_hours: Decimal = Field(ge=0)
    whole_pay_over: Decimal = Field(ge=0)
    advanced_hours: Decimal | None = Field(default=None, gt=0)
    provenance: RuleProvenance
