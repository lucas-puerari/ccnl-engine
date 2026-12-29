"""What a CCNL pays its home workers on top of the tariffs."""

from __future__ import annotations

from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["HomeWorkRules"]

type _Share = Annotated[Decimal, Field(gt=Decimal(0), lt=Decimal(1))]


class HomeWorkRules(BaseModel):
    """The home workers, paid by full piecework tariffs, and their percentages.

    L. 877/1973 art. 8 pays them by "tariffe di cottimo pieno risultanti dai
    contratti collettivi"; percentages of that pay stand for the thirteenth,
    the ferie, the holidays and the TFR.

    Attributes:
        role: Code of the worker's role (``Employment.roles``).
        minimum_gain: Share above the hourly pay of an inside worker the
            tariffs yield at least (Comunicazione art. 54 point 6 a: 0.07);
            ``None`` for a CCNL without one.
        indirect_share: Share of the pay in place of the thirteenth, the
            ferie and the holidays (point 6 b: 0.22), paid with each run.
        tfr_share: Share set aside in place of the TFR (point 6 c: 0.074).
        expenses_share: Share that refunds machines, premises, energy and
            accessories (point 6 d: 0.03); ``None`` for a CCNL without one.
        incapacity_share: Additional flat compensation for periods of incapacity,
            on the same tariff earnings; ``None`` when the clause has none.
        night_share: Inside-worker premium for indispensable overnight hours.
        holiday_share: Inside-worker premium for indispensable holiday hours.
        night_holiday_share: Inside-worker premium when both coincide.
        pre_1993_pension_role: Role identifying a home worker first insured
            before the fund's cohort boundary; ``None`` without this clause.
        pre_1993_pension_tfr_share: Portion of the ERN-only tariff transferred
            to the fund, instead of a portion of the TFR after IVS deduction.
        pre_1993_pension_employer_rate: Employer's cohort rate including
            any insurance contribution, if different from the general rate.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    role: str
    minimum_gain: _Share | None = None
    indirect_share: _Share
    tfr_share: _Share
    expenses_share: _Share | None = None
    incapacity_share: _Share | None = None
    night_share: _Share | None = None
    holiday_share: _Share | None = None
    night_holiday_share: _Share | None = None
    pre_1993_pension_role: str | None = None
    pre_1993_pension_tfr_share: _Share | None = None
    pre_1993_pension_employer_rate: TimeSeries | None = None
    provenance: RuleProvenance
