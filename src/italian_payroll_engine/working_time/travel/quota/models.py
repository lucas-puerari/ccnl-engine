"""The CCNL amounts of a trasferta by its meals and lodging."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.working_time.travel.band.models import TravelAllowanceBand

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent

__all__ = ["FuelMileage", "FuelMileageRule", "TravelQuotas"]


class FuelMileage(BaseModel):
    """Certified inputs for an approved private vehicle journey.

    ``exempt_limit`` is the maximum total documented refund exempt from tax
    and contributions under the circumstances, not a limit to the CCNL pay.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    fuel_price: Decimal = Field(gt=0)
    tolls: Decimal = Field(ge=0)
    exempt_limit: Decimal = Field(ge=0)


class FuelMileageRule(BaseModel):
    """Reimburse a fraction of a litre per kilometre plus documented tolls."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    from_day: date
    litre_share: Decimal = Field(gt=0, le=1)
    provenance: RuleProvenance

    def refund(
        self, kilometres: Decimal, facts: FuelMileage
    ) -> tuple[Decimal, Decimal]:
        """Price authorised travel from the distance, current fuel price and tolls.

        Returns:
            The gross reimbursement and its exempt part.
        """
        gross = money(kilometres * facts.fuel_price * self.litre_share + facts.tolls)
        return gross, min(gross, money(facts.exempt_limit))


class TravelQuotas(BaseModel):
    """CCNL amounts of a trasferta by its meals and lodging.

    Federmeccanica art. 7 (Sez. Quarta, Titolo I): "Trasferta intera" for
    two meals and the overnight stay, otherwise a "Quota per il pasto
    meridiano o serale" for each meal and a "Quota per il pernottamento",
    each due on its own conditions (distance, return times).

    Attributes:
        whole: Amount of a day with both meals and the overnight stay;
            ``None`` when the CCNL sets none, and the day is its quotas.
        meal: Amount of each meal.
        breakfast: Separate domestic breakfast charge, when the CCNL sets one.
        overnight: Amount of the overnight stay.
        abroad_meal: Amount of each meal abroad; ``None`` when the CCNL
            sets none, and a trasferta abroad is not priced.
        abroad_overnight: Amount of the overnight stay abroad, with
            ``abroad_meal``.
        above_hours: Hours of service away a day must exceed for any quota
            (Autorimesse art. 22: none when the service "non superi nel
            complesso le 6 ore continuative"); ``None`` for no threshold.
        in_kind_bands: Spans of hours away paid in place of the quotas when
            board and lodging are agreed in kind (Autorimesse art. 22: the
            treatment "convenzionato alla pari con il trattamento di vitto e
            alloggio dei viaggiatori"); empty without them.
        harsh_site_increase: Share each amount rises by in the high mountains
            or underground (Federmeccanica: "maggiorati del 10 per cento"),
            rounded to the cent; ``None`` without one.
        provenance: Source of the amounts.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    whole: TimeSeries | None = None
    breakfast: TimeSeries | None = None
    meal: TimeSeries
    overnight: TimeSeries
    abroad_meal: TimeSeries | None = None
    abroad_overnight: TimeSeries | None = None
    above_hours: Decimal | None = Field(default=None, ge=Decimal(0))
    in_kind_bands: tuple[TravelAllowanceBand, ...] = ()
    harsh_site_increase: Decimal | None = Field(default=None, gt=Decimal(0))
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _abroad_pair(self) -> Self:
        if (self.abroad_meal is None) != (self.abroad_overnight is None):
            msg = "the quotas abroad need both the meal and the overnight stay"
            raise ValueError(msg)
        return self

    def raised(self, amount: Decimal, event: TravelAllowanceEvent) -> Decimal:
        """Return an amount of the table for the place of the trasferta.

        Returns:
            ``amount``, raised by ``harsh_site_increase`` and rounded to the
            cent in the high mountains or underground.
        """
        if not event.harsh_site or self.harsh_site_increase is None:
            return amount
        return money(amount * (1 + self.harsh_site_increase))
